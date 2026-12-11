import os

os.environ["QT_QPA_PLATFORM"] = "offscreen"
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ["QT_QPA_FONTDIR"] = os.path.join(os.environ["WINDIR"], "Fonts")
import app
import core
import lab
from PIL import Image
from PySide6.QtCore import QEvent

qt = app.QApplication([])


def dispose(w):
    w.close()
    qt.processEvents()
    w.deleteLater()
    qt.sendPostedEvents(None, QEvent.Type.DeferredDelete)


class Tests(unittest.TestCase):
    def click(self, title):
        next(
            b for b in self.w.findChildren(app.QPushButton) if b.text() == title
        ).click()

    def test_consent_focus(self):
        w = self.w
        with patch.object(app, "ask", return_value="Study"):
            w.create_profile()
        self.assertEqual(w.index, 17)
        with patch.object(app, "info") as notice:
            self.click("Save consent and choose activity")
            notice.assert_called_once()
        self.assertEqual(w.get("flags"), "")
        w.findChildren(app.QCheckBox)[-1].setChecked(True)
        self.click("Save consent and choose activity")
        self.assertEqual(w.get("flags"), "000")
        w.go(3)
        w.start()
        w.meter.seconds = 1501
        with (
            patch.object(core.Meter, "tick", return_value=True),
            patch.object(app, "info") as notice,
        ):
            w.tick()
            notice.assert_called_once()
        self.assertTrue(w.paused)
        with patch.object(app, "confirm", return_value=True):
            w.cancel()
        self.assertEqual(w.rows(), [])

    def test_settings_and_rules(self):
        w = self.w
        w.open("Test", 18)
        w.findChild(app.QComboBox).setCurrentText("Dark")
        self.click("Save preferences")
        w.go(9)
        self.click("Snooze 1 hour")
        self.assertGreater(float(w.get("mute")), time.time())
        self.click("Enable")
        self.assertEqual(w.get("mute"), "0")
        w.welcome()
        w.open("Test")
        self.assertEqual(w.get("theme"), "Dark")
        self.assertEqual(w.index, 9)
        w.go(18)
        with patch.object(app, "confirm", return_value=True):
            self.click("Delete profile")
        self.assertFalse((self.home / "Test.db").exists())

    def test_baseline_reset(self):
        w = self.w
        w.open("_demo", 8)
        import statistics

        center = statistics.median(json.loads(r["x"])[0] for r in w.rows()[-30:])
        self.assertTrue(
            any(
                f"Keys/min    {center:.2f}" in l.text()
                for l in w.findChildren(app.QLabel)
            )
        )
        self.click("Reset baseline from next session")
        self.assertEqual(w.get("reset"), "120")

    def test_no_leakage(self):
        data = [(json.loads(x), y) for _, _, _, x, y in lab.demo()]
        data[-1][0][0] = 999999
        with patch.object(lab, "algos", ["Logistic"]):
            a = lab.experiment(data, [0, 1])[0]
            b = lab.experiment(data, [0, 1])[0]
        self.assertEqual(a["matrix"], b["matrix"])
        self.assertNotIn(999999, [x[0] for x in a["x"]])
        a["version"] = "unsupported"
        with self.assertRaises(ValueError):
            lab.explain(a, data[0][0])

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.w = app.App(self.home)
        self.w.show()

    def tearDown(self):
        dispose(self.w)
        self.tmp.cleanup()

    def shot(self, name):
        qt.processEvents()
        self.w.grab().save("Screenshots/" + name + ".png")
        im = Image.open("Screenshots/" + name + ".png")
        im.thumbnail((780, 480))
        im.save("build/" + name + ".png")

    def test_routes(self):
        self.shot("Welcome")
        for profile in ["_demo", "Test"]:
            self.w.open(profile)
            for size in [(1366, 768), (1920, 1080)]:
                self.w.resize(*size)
                for i in range(20):
                    self.w.go(i)
                    qt.processEvents()
                    self.assertEqual(self.w.index, i)
                    self.assertEqual(
                        self.w.viewport_area.horizontalScrollBar().maximum(),
                        0,
                        (profile, size, i),
                    )
            self.w.welcome()

    def test_lifecycle(self):
        w = self.w
        w.open("Test")
        w.start()
        self.assertIsNone(w.meter)
        self.assertEqual(w.index, 17)
        w.put("flags", "000")
        w.go(0)
        w.start()
        w.meter.sample(65, None, set(), None)
        w.pause()
        self.assertTrue(w.paused)
        w.pause()
        with patch.object(app.QInputDialog, "getItem", return_value=("4 High", True)):
            w.end()
        w.welcome()
        w.open("Test")
        r = w.rows()[0]
        self.assertEqual(r["rating"], 4)
        self.assertEqual(r["seconds"], 65)
        self.assertEqual(json.loads(r["x"]), [None] * 5)

    def test_aggregate(self):
        m = core.Meter([True] * 3, set())
        m.sample(30, 1, set(), (1, 1))
        m.sample(30, 2, {1, 8, 65}, (4, 5))
        self.assertEqual(m.values(), [2, 0.5, 5, 1, 1])

    def test_backup(self):
        w = self.w
        w.open("Test")
        w.put("theme", "Dark")
        p = self.home / "x.bak"
        core.backup(w.db, p)
        w.put("theme", "Light")
        core.restore(w.db, p)
        self.assertEqual(w.get("theme"), "Dark")
        d = core.database(self.home / "d.db", True)
        d.close()
        with self.assertRaises(ValueError):
            core.restore(w.db, self.home / "d.db")

    def test_readiness(self):
        for y in [None, 1]:
            with self.assertRaises(ValueError):
                lab.experiment([([1], y)] * 50, [0])

    def test_import(self):
        r = {
            "source": "Personal",
            "id": 1,
            "x": "[0,null,1,2,3]",
            "stamp": "2025-01-01 10:00:00",
            "activity": "Test",
            "seconds": 60,
            "rest": 0,
            "rating": 3,
            "notes": "",
            "feedback": "",
            "included": "1",
            "state": "complete",
        }
        self.assertEqual(len(core.validate([r])), 1)
        for rows in [
            [r, r],
            [dict(r, source=app.banner)],
            [dict(r, x="[1,2,3,4,NaN]")],
            [dict(r, rating=6)],
        ]:
            with self.assertRaises(ValueError):
                core.validate(rows)

    def test_cohort(self):
        data = [
            (t, a, s, x, y, "", "", 1, "complete", 0) for t, a, s, x, y in lab.demo()
        ]
        self.assertEqual(
            sum(lab.explore([json.loads(r[3]) for r in data])["group_counts"]), 120
        )
        with self.assertRaises(ValueError):
            lab.cohort([data, data[::-1]])
        other = [
            (
                "2026" + r[0][4:],
                r[1],
                r[2],
                json.dumps([i % 31, 0.05, 125 + i, 4, 1]),
                *r[4:],
            )
            for i, r in enumerate(data)
        ]
        result = lab.cohort([data, other])
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["test"], 24)

    def test_tasks(self):
        w = self.w
        w.open("Test", 5)
        with patch.object(app, "ask", return_value="Read"):
            next(
                b for b in w.findChildren(app.QPushButton) if b.text() == "Add task"
            ).click()
        next(
            b for b in w.findChildren(app.QPushButton) if b.text() == "Complete"
        ).click()
        self.assertEqual(w.db.execute("select done from tasks").fetchone()[0], 1)

    def test_recovery(self):
        w = self.w
        w.open("Test")
        w.put("flags", "000")
        w.go(0)
        w.start()
        w.checkpoint()
        dispose(w)
        self.w = app.App(self.home)
        with patch.object(app, "info"):
            self.w.open("Test")
        self.assertEqual(self.w.rows()[0]["state"], "recovered")
        self.assertFalse(self.w.rows()[0]["included"])

    def test_research(self):
        w = self.w
        w.open("_demo")
        self.shot("Overview")
        w.go(12)
        next(
            b for b in w.findChildren(app.QPushButton) if b.text() == "Run comparison"
        ).click()
        start = time.time()
        with patch.object(app, "info", side_effect=AssertionError):
            while w.job and time.time() - start < 180:
                w.tick()
                time.sleep(0.05)
        self.assertEqual(len(w.runs()), 6)
        self.shot("Results")
        for i, t, r in w.runs():
            self.assertEqual(len(r["x"]), 96)
            self.assertEqual(sum(map(sum, r["matrix"])), 24)
            self.assertIn("Model scores", lab.explain(r, json.loads(w.rows()[-1]["x"])))
        app.report("Test-Reports/Demo.pdf", True, w.rows(), w.runs())
        with patch.object(app, "save", return_value=str(self.home / "demo.csv")):
            w.export(w.rows())
        self.assertIn(
            "SYNTHETIC", (self.home / "demo.csv").read_text(encoding="utf-8-sig")
        )
        w.welcome()
        w.open("Test")
        self.assertEqual(w.runs(), [])
        self.assertEqual(w.rows(), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
