"""Independent offscreen integration checks. No real users or Windows input."""

import csv
import gc
import io
import json
import sqlite3
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import app
import core
import lab
import test_app
from PIL import Image
from PySide6.QtCore import QEvent

qt = test_app.qt
evidence = Path("Test-Reports/Audit")
evidence.mkdir(parents=True, exist_ok=True)
faults = []


def error(kind, e, tb):
    import traceback

    faults.append(str(e))
    traceback.print_exception(kind, e, tb)


def fixture(n=120, offset=0):
    return [
        dict(
            source="Personal",
            id=str(i + 1),
            stamp=f"2025-04-{1 + i // 24:02} {i % 24:02}:00:00",
            activity=["Read", "Code"][i % 2],
            seconds="300",
            rest="20",
            rating=str(i % 5 + 1),
            x=json.dumps([5 + i + offset, 0.03, 220 + i, 4, 3]),
            notes="",
            feedback="",
            included="1",
            state="complete",
        )
        for i in range(n)
    ]


class Audit(unittest.TestCase):
    def test_mocked_windows_and_minimization(self):
        from unittest.mock import MagicMock

        fake = MagicMock()
        user = fake.user32
        user.GetForegroundWindow.return_value = 21
        user.GetAsyncKeyState.return_value = 0
        with patch.object(core.c, "windll", fake):
            meter = core.Meter([True, False, False], set())
            self.assertTrue(meter.tick())
            user.GetAsyncKeyState.side_effect = lambda code: (
                32768 if code in [8, 65] else 0
            )
            self.assertTrue(meter.tick())
            self.assertEqual(meter.counts, [2, 1, 0, 0, 0])
            user.GetCursorPos.assert_not_called()
            user.GetAsyncKeyState.reset_mock()
            window = core.Meter([False, False, True], set())
            self.assertTrue(window.tick())
            user.GetForegroundWindow.return_value = 25
            self.assertTrue(window.tick())
            self.assertEqual(window.counts[4], 1)
            user.GetAsyncKeyState.assert_not_called()
            blocked = core.Meter([True, True, True], {"private.exe"})
            fake.kernel32.OpenProcess.return_value = 11

            def get_path(handle, level, buf, size):
                buf.value = r"C:\Test\Private.exe"
                return True

            fake.kernel32.QueryFullProcessImageNameW.side_effect = get_path
            self.assertFalse(blocked.tick())
            user.GetAsyncKeyState.assert_not_called()
            user.GetCursorPos.assert_not_called()
            blocked.last -= 5
            self.assertFalse(blocked.tick())
            self.assertEqual(blocked.seconds, 0)
        w = self.w
        w.open("NoInput")
        w.put("flags", "000")
        w.start()
        w.meter.sample(61, 21, {65}, (5151, 7123))
        w.checkpoint()
        row = dict(w.db.execute("select * from sessions").fetchone())
        self.assertEqual(json.loads(row["x"]), [None] * 5)
        self.assertNotIn("5151", str(row))
        self.assertNotIn("7123", str(row))

    def test_abrupt_restart(self):
        import subprocess

        code = """import core,sys,os
db=core.database(sys.argv[1])
db.execute("insert into sessions(stamp,activity,seconds,x,state,included) values('2025-01-01 10:00:00','Read',0,'[]','live',0)")
os._exit(9)"""
        result = subprocess.run(
            [sys.executable, "-c", code, str(self.home / "Lost.db")], cwd="Source-Code"
        )
        self.assertEqual(result.returncode, 9)
        self.w.open("Lost")
        row = self.w.rows()[0]
        self.assertEqual(row["state"], "recovered")
        self.assertEqual(json.loads(row["x"]), [None] * 5)
        self.assertFalse(row["included"])
        self.assertIsNone(self.w.meter)
        self.w.welcome()
        self.w.open("Lost")
        self.assertEqual(self.info.call_count, 1)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.w = app.App(self.home)
        self.w.show()
        self.stack = []
        self.old = sys.excepthook
        sys.excepthook = error
        faults.clear()
        for target, value in [("info", None), ("confirm", True)]:
            p = patch.object(app, target, return_value=value)
            setattr(self, target, p.start())
            self.stack.append(p)

    def tearDown(self):
        test_app.dispose(self.w)
        for p in self.stack:
            p.stop()
        self.tmp.cleanup()
        sys.excepthook = self.old
        self.assertFalse(faults)

    def click(self, name):
        qt.processEvents()
        hits = [
            b
            for b in self.w.findChildren(app.QPushButton)
            if b.text() == name and b.isVisible()
        ]
        self.assertTrue(hits, name)
        hits[0].click()
        qt.processEvents()
        self.assertFalse(faults)

    def wait(self):
        start = time.monotonic()
        while self.w.job and time.monotonic() - start < 150:
            self.w.tick()
            qt.processEvents()
            time.sleep(0.03)
        self.assertFalse(self.w.job)

    def write(self, name, rows):
        p = self.home / name
        with p.open("w", encoding="utf8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        return str(p)

    def test_real_workflow_timer_only(self):
        w = self.w
        with patch.object(app, "ask", return_value="CON"):
            self.click("Create a local profile")
        self.assertIsNone(w._db)
        with patch.object(app, "ask", return_value="Study"):
            self.click("Create a local profile")
        ex = w.findChild(app.QLineEdit)
        ex.setText("bad/path")
        w.findChildren(app.QCheckBox)[-1].setChecked(True)
        self.click("Save consent and choose activity")
        self.assertEqual(w.get("flags"), "")
        ex.setText("NOTEPAD.EXE")
        self.click("Save consent and choose activity")
        self.assertEqual(w.get("exclude"), "notepad.exe")
        self.click("Review consent")
        self.assertEqual(w.index, 17)
        w.go(0)
        w.activityBox.setEditText("Custom field")
        with patch.object(core.c, "windll", None):
            self.click("Start session")
            w.tick()
            with patch.object(app, "ask", return_value="=Never execute"):
                self.click("Notes")
            self.click("Pause")
            frozen = w.meter.seconds
            w.tick()
            self.assertEqual(w.meter.seconds, frozen)
            self.click("Resume")
            w.go(5)
            self.click("Pause session")
            self.click("Resume session")
            w.go(17)
            with patch.object(
                app.QInputDialog, "getItem", return_value=("2 Low", True)
            ):
                self.click("Stop and save")
        self.assertEqual(w.rows()[0]["rating"], 2)
        self.assertEqual(w.rows()[0]["x"], json.dumps([None] * 5))
        self.click("Profiles")
        self.click("Open profile")
        w.go(0)
        self.assertEqual(w.activityBox.currentText(), "Custom field")
        self.click("Start session")
        w.go(17)
        self.click("Discard session")
        self.assertEqual(len(w.rows()), 1)
        w.go(18)
        p = self.home / "copy.bak"
        with patch.object(app, "save", return_value=str(p)):
            self.click("Create private backup")
        w.put("flags", "111")
        with patch.object(
            app.QFileDialog, "getOpenFileName", return_value=(str(p), "")
        ):
            self.click("Restore personal backup")
        self.click("Open profile")
        self.assertEqual(w.index, 17)
        self.assertEqual(w.get("flags"), "")
        self.assertEqual(len(w.rows()), 1)
        with self.assertRaises(ValueError):
            core.backup(w.db, w.path)
        with self.assertRaises(ValueError):
            core.restore(w.db, w.path)
        self.assertEqual(w.db.execute("pragma integrity_check").fetchone()[0], "ok")
        print(
            "Schema",
            list(w.db.execute("pragma user_version").fetchone()),
            [
                r[0]
                for r in w.db.execute(
                    "select name from sqlite_master where type='table'"
                )
            ],
        )

    def test_dataset_and_study(self):
        w = self.w
        w.open("Test", 11)
        files = [
            self.write("p1.csv", fixture()),
            self.write("p2.csv", fixture(offset=2)),
        ]
        with patch.object(
            app.QFileDialog, "getOpenFileName", return_value=(files[0], "")
        ):
            self.click("Import my personal CSV into empty profile")
        self.assertEqual(len(w.rows()), 120)

        def select():
            table = w.findChild(app.QTableWidget)
            table.selectRow(0)
            return table

        table = select()
        search = w.findChild(app.QLineEdit)
        search.setText("zzzz")
        self.assertTrue(table.isRowHidden(0))
        search.clear()
        select()
        self.click("Details")
        with patch.object(app, "save", return_value=str(self.home / "selected.csv")):
            self.click("Export")
        with (self.home / "selected.csv").open(encoding="utf-8-sig") as stream:
            self.assertEqual(len(core.read_sessions(stream)), 1)
        with patch.object(app, "ask", return_value="Useful"):
            self.click("Feedback")
        self.assertEqual(w.rows()[-1]["feedback"], "Useful")
        select()
        with patch.object(
            app.QInputDialog, "getItem", return_value=("Remove rating", True)
        ):
            self.click("Rate")
        self.assertIsNone(w.rows()[-1]["rating"])
        select()
        self.click("Include / exclude")
        self.assertEqual(w.rows()[-1]["included"], 0)
        select()
        self.click("Delete")
        self.assertEqual(len(w.rows()), 119)
        with patch.object(app, "save", return_value=str(self.home / "snapshot.json")):
            self.click("Export dataset snapshot")
        w.go(10)
        out = self.home / "study.json"
        with (
            patch.object(app.QFileDialog, "getOpenFileNames", return_value=(files, "")),
            patch.object(app, "save", return_value=str(out)),
        ):
            self.click("Compare pooled and personal models")
            self.wait()
        self.assertEqual(len(json.loads(out.read_text())["participant macro F1"]), 2)
        w.go(14)
        with patch.object(app, "save", return_value=str(out)):
            self.click("Cluster and flag unusual sessions")
            self.wait()
        self.assertEqual(
            sum(json.loads(out.read_text())["descriptive patterns"]["group_counts"]),
            119,
        )

    def test_controls_and_consent(self):
        w = self.w
        w.open("Test", 0)
        w.put("flags", "111")
        w.start()
        self.assertIsNone(w.meter)
        w.go(5)
        for name in ["Delete", "Toggle"]:
            with patch.object(app, "ask", return_value=name):
                self.click("Add task")
            with patch.object(app, "ask", return_value="Updated"):
                self.click("Edit")
            self.assertEqual(
                w.db.execute("select title from tasks").fetchone()[0], "Updated"
            )
            self.click("Complete")
            self.click("Reopen")
            self.click("Delete")
        w.go(9)
        self.click("Disable")
        self.assertGreater(float(w.get("mute")), time.time())
        self.click("Enable")
        w.go(3)
        self.click("Toggle navigation")
        self.assertTrue(w.nav.isHidden())
        self.click("Menu")
        self.click("Change focus and break lengths")
        fields = w.findChildren(app.QLineEdit)
        fields[0].setText("0")
        self.click("Save preferences")
        self.assertEqual(w.index, 18)
        fields[0].setText("12")
        fields[1].setText("4")
        w.findChild(app.QCheckBox).setChecked(True)
        self.click("Save preferences")
        self.assertTrue(w.nav.item(12).isHidden())
        self.assertEqual((w.get("focus"), w.get("break")), ("12", "4"))
        self.click("Tasks")
        self.assertEqual(w.index, 5)
        w.go(0)
        self.click("Focus")
        self.assertEqual(w.index, 3)
        w.go(0)
        self.click("Reports")
        self.assertEqual(w.index, 16)

    def test_ml_metrics_and_exports(self):
        import pypdfium2 as pdf
        from sklearn.metrics import balanced_accuracy_score, f1_score, log_loss

        w = self.w
        self.click("Explore demonstration mode")
        self.click("Open model training")
        edits = w.findChildren(app.QLineEdit)
        edits[-1].setText("bad")
        self.click("Run comparison")
        self.assertFalse(w.job)
        edits[-1].setText("42")
        self.click("Run comparison")
        self.click("Cancel after current model")
        self.wait()
        self.assertFalse(w.runs())
        self.click("Run comparison")
        self.wait()
        self.assertEqual(len(w.runs()), 6)
        test = w.rows()[96:]
        truth = [int(r["rating"] >= 3) + int(r["rating"] >= 4) for r in test]
        x = [json.loads(r["x"]) for r in test]
        for i, t, r in w.runs():
            model = lab.fit(r)
            pred = model.predict(x)
            self.assertAlmostEqual(
                f1_score(truth, pred, average="macro"),
                r["report"]["macro avg"]["f1-score"],
            )
            self.assertAlmostEqual(log_loss(truth, model.predict_proba(x)), r["loss"])
            self.assertAlmostEqual(balanced_accuracy_score(truth, pred), r["balanced"])
            print(
                "SYNTHETIC",
                r["algorithm"],
                r["train"],
                r["test"],
                round(r["report"]["macro avg"]["f1-score"], 5),
            )
        w.findChild(app.QComboBox).setCurrentIndex(1)
        self.click("Set active version")
        self.assertEqual(w.get("model"), "5")
        w.go(15)
        self.click("Explain latest session")
        self.assertTrue(
            any("Model scores" in x.text() for x in w.findChildren(app.QLabel))
        )
        for i, b, filename in [
            (13, "Export metrics", "metrics.json"),
            (16, "Export all sessions as CSV", "demo.csv"),
            (16, "Save JSON snapshot", "demo.json"),
            (16, "Save session and evaluation PDF", "demo.pdf"),
        ]:
            w.go(i)
            with patch.object(app, "save", return_value=str(self.home / filename)):
                self.click(b)
        self.assertNotIn(
            "x", json.loads((self.home / "metrics.json").read_text())["runs"][0][2]
        )
        self.assertEqual(len(json.loads((self.home / "demo.json").read_text())), 120)
        with pdf.PdfDocument(self.home / "demo.pdf") as doc:
            self.assertEqual(len(doc), 4)
            for page in doc:
                self.assertIn("SYNTHETIC", page.get_textpage().get_text_range())
        with (self.home / "demo.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
            with self.assertRaises(ValueError):
                core.validate([dict(r, source="Personal") for r in rows])
        w.go(12)
        self.click("Results")
        self.assertEqual(w.index, 13)
        w.go(18)
        self.click("Reset demonstration")
        self.click("Explore demonstration mode")
        self.assertFalse(w.runs())
        self.assertEqual(len(w.rows()), 120)

    def test_validation(self):
        for rows in ([([float("nan")], 3)], [([2], 9)], [([float("inf")], 3)]):
            with self.assertRaises(ValueError):
                lab.experiment(rows, [0])
        with self.assertRaises(ValueError):
            core.read_sessions(io.StringIO("id,id\n1,2"))
        r = fixture(1)[0]
        with self.assertRaises(ValueError):
            core.validate([r, dict(r, id="2")])
        w = self.w
        w.open("Local")
        w.put("flags", "000")
        w.db.execute("insert into runs(title,recipe) values('fixture','{}')")
        w.start()
        with patch.object(app.QInputDialog, "getItem", return_value=("4 High", True)):
            w.end()
        self.assertEqual(len(w.runs()), 1)
        with patch.object(
            app.QInputDialog, "getItem", return_value=("3 Moderate", True)
        ):
            w.rate(w.rows()[0]["id"])
        self.assertFalse(w.runs())
        bad = self.home / "bad.bak"
        core.backup(w.db, bad)
        with sqlite3.connect(bad) as db:
            db.execute("create view unexpected as select * from sessions")
        db.close()
        with self.assertRaises(ValueError):
            core.restore(w.db, bad)
        self.assertEqual(w.rows()[0]["rating"], 3)

    def test_layout_and_lifetime(self):
        w = self.w
        w.open("_demo")
        w.resize(1024, 650)
        shots = []
        counts = []
        for n in range(4):
            w.theme(["Light", "Dark", "System", "Light"][n])
            for i in range(20):
                w.go(i)
                qt.processEvents()
                qt.processEvents()
                self.assertEqual(
                    w.viewport_area.horizontalScrollBar().maximum(), 0, (n, i)
                )
                self.assertTrue(app.banner in w.status.text())
                for item in w.viewport_area.widget().findChildren(app.QLabel):
                    if item.text():
                        self.assertGreaterEqual(
                            item.height(),
                            item.fontMetrics().height() - 1,
                            (i, item.text(), item.height()),
                        )
                if i in (4, 8):
                    self.assertGreater(w.viewport_area.verticalScrollBar().maximum(), 0)
                if n < 2:
                    name = Path("build") / f"route-{n}-{i}.png"
                    w.grab().save(str(name))
                    with Image.open(name) as image:
                        shots.append(image.convert("RGB").resize((256, 163)))
            qt.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            gc.collect()
            counts.append(len(qt.allWidgets()))
        print("Qt widget counts after each 20-route cycle", counts)
        self.assertLessEqual(counts[-1], counts[0] + 5)
        for n in range(2):
            grid = Image.new("RGB", (1024, 815))
            for i, pic in enumerate(shots[n * 20 : n * 20 + 20]):
                grid.paste(pic, ((i % 4) * 256, i // 4 * 163))
            grid.save(evidence / f"views-{n}.png")
        w.go(3)
        self.click("Choose a personal profile")
        self.assertFalse(w._db)


if __name__ == "__main__":
    unittest.main(verbosity=2)
