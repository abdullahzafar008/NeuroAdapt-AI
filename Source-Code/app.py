import csv
import json
import os
import queue
import re
import sqlite3
import statistics
import sys
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path

import core
import lab
from PySide6.QtCore import QLockFile, Qt, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

routes = [
    "Overview",
    "Live Session",
    "Sessions",
    "Focus",
    "Insights",
    "Tasks",
    "Activity Trends",
    "Workload",
    "Personal Baseline",
    "Recommendations",
    "Research Lab",
    "Dataset Manager",
    "Model Training",
    "Model Comparison",
    "Experiments",
    "Explainability",
    "Reports",
    "Privacy",
    "Settings",
    "Help and Learning",
]
activities = [
    "Programming",
    "Studying",
    "Reading",
    "Writing",
    "Research",
    "Graphic Design",
    "Data Analysis",
    "General Office Work",
    "Custom Activity",
]
banner = "DEMONSTRATION MODE — SYNTHETIC DATA"


def now():
    return datetime.now().isoformat(" ", timespec="seconds")


def duration(s):
    return "%02d:%02d:%02d" % (s // 3600, s // 60 % 60, s % 60)


def label(t, style=""):
    l = QLabel(str(t))
    l.setTextFormat(Qt.TextFormat.PlainText)
    l.setWordWrap(True)
    l.setStyleSheet(style)
    return l


def button(t, fn, primary=False):
    b = QPushButton(t)
    b.clicked.connect(lambda: fn())
    b.setObjectName("primary" if primary else "action")
    return b


def row(*items):
    h = QHBoxLayout()
    for i in items:
        h.addWidget(i)
    return h


def combo(items, current=""):
    c = QComboBox()
    c.addItems(items)
    c.setCurrentText(current)
    return c


def info(t):
    box = QMessageBox()
    box.setWindowTitle("NeuroAdapt AI")
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setText(str(t))
    box.exec()


def confirm(t):
    return QMessageBox.question(None, "NeuroAdapt AI", t) == QMessageBox.Yes


def ask(t, value=""):
    v, ok = QInputDialog.getText(None, "NeuroAdapt AI", t, text=value)
    return v.strip() if ok else ""


def save(suffix):
    path = QFileDialog.getSaveFileName(
        None,
        "Save a private copy",
        "NeuroAdapt-" + datetime.now().strftime("%Y%m%d-%H%M%S") + "." + suffix,
        "Files (*." + suffix + ")",
    )[0]
    if path and Path(path).suffix.lower() != "." + suffix:
        raise ValueError("Choose a ." + suffix + " filename to protect other files.")
    return path


def summary(rows):
    return "\n".join(
        f"{r['stamp']}   {r['activity']}   {duration(r['seconds'])}   Rating {r['rating'] or '—'}"
        for r in rows
    )


class App(QWidget):
    def __init__(self, home):
        super().__init__()
        self.home = home
        self.resize(1130, 750)
        self.setWindowTitle("NeuroAdapt AI")
        self.setWindowIcon(QIcon(str(Path(__file__).with_name("logo.ico"))))
        self._db: sqlite3.Connection | None = None
        self.meter = self.job = None
        self.paused = False
        self.since = 0.0
        self.messages: queue.Queue = queue.Queue()
        self.index = -1
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(250)
        self.layoutMain = QHBoxLayout(self)
        self.layoutMain.setContentsMargins(0, 0, 0, 0)
        self.nav = QListWidget()
        self.nav.setFixedWidth(215)
        self.nav.addItems(routes)
        self.nav.currentRowChanged.connect(self.page)
        self.layoutMain.addWidget(self.nav)
        right = QVBoxLayout()
        self.layoutMain.addLayout(right, 1)
        self.status = label("")
        self.status.setObjectName("status")
        self.menu_button = button(
            "Menu", lambda: self.nav.setVisible(self.nav.isHidden())
        )
        self.profile_button = button("Profiles", self.welcome)
        self.quick = button("Pause monitoring", self.pause)
        top = row(self.menu_button, self.status, self.quick, self.profile_button)
        top.setStretch(1, 1)
        top.setContentsMargins(14, 10, 14, 0)
        right.addLayout(top)
        self.viewport_area = QScrollArea()
        self.viewport_area.setWidgetResizable(True)
        right.addWidget(self.viewport_area)
        self.welcome()

    def theme(self, choice):
        dark = choice == "Dark" or (
            choice == "System"
            and QApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark
        )
        bg, fg, panel, border, accent = (
            ("#111418", "#E8EDF3", "#191D23", "#374354", "#91b4ff")
            if dark
            else ("#F6F7F9", "#18212B", "#FFFFFF", "#dbe1eb", "#245cca")
        )
        self.setStyleSheet(f"""QWidget{{font:10pt 'Segoe UI';color:{fg};background:{bg}}} QScrollArea{{border:none}}
  QListWidget,QTableWidget,QComboBox,QLineEdit,QPushButton,QHeaderView::section{{background:{panel};border:1px solid {border};border-radius:6px;padding:7px}}
  QListWidget::item{{padding:7px 12px;border-radius:5px}} QListWidget::item:selected,QPushButton#primary,QTableWidget::item:selected{{background:#245cca;color:white}}
  QPushButton:hover,QPushButton:focus,QLineEdit:focus{{border:1px solid {accent}}} QLabel#status{{color:{accent};font-weight:600;padding:6px}}
  QProgressBar{{background:{panel};border:0;height:13px;color:{fg}}}QProgressBar::chunk{{background:#5182d8}}""")

    def clear(self, title):
        w = QWidget()
        self.box = QVBoxLayout(w)
        self.box.setContentsMargins(30, 18, 30, 28)
        self.box.setSpacing(13)
        self.box.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.viewport_area.setWidget(w)
        self.add(label(title, 'font:600 22pt "Segoe UI"'))

    def add(self, *items):
        for i in items:
            if isinstance(i, str):
                i = label(i)
            if isinstance(i, QHBoxLayout):
                self.box.addLayout(i)
            else:
                self.box.addWidget(i)

    @property
    def db(self) -> sqlite3.Connection:
        if self._db is None:
            raise RuntimeError("Open a profile first.")
        return self._db

    def welcome(self):
        if self.meter or self.job:
            return info("Finish the session or stop training first.")
        if self._db:
            self.db.close()
            self._db = None
        self.nav.hide()
        self.menu_button.hide()
        self.quick.hide()
        self.profile_button.hide()
        self.index = -1
        self.nav.setCurrentRow(-1)
        self.theme("System")
        self.status.setText("NeuroAdapt AI     /     Monitoring off")
        self.clear("NeuroAdapt AI")
        self.add("A computer that learns how you work")
        self.add(
            "Track work sessions privately and compare your own workload ratings with interaction patterns. Everything stays on this computer. Profiles are separate files, without passwords.",
            "LOCAL WORKSPACE",
        )
        profiles = combo(
            sorted(p.stem for p in self.home.glob("*.db") if p.stem != "_demo")
        )
        if profiles.count():
            self.add(
                row(
                    profiles,
                    button(
                        "Open profile", lambda: self.open(profiles.currentText()), True
                    ),
                )
            )
        self.add(
            button("Create a local profile", self.create_profile, True),
            "NEW TO NEUROADAPT?",
            "Explore 120 simulated sessions and train real models without enabling any sensors.",
            button("Explore demonstration mode", lambda: self.open("_demo")),
        )

    def create_profile(self):
        name = ask("Choose a short alias using letters, numbers, spaces or hyphens.")
        if not name:
            return
        if (
            not re.fullmatch("[a-zA-Z0-9 -]{1,32}", name)
            or (self.home / (name + ".db")).exists()
            or Path(name + ".db").is_reserved()
        ):
            return info("Choose another alias.")
        self.open(name, 17)

    def open(self, name, index=None):
        self.name = name
        self.demo = name == "_demo"
        self.path = self.home / (name + ".db")
        self._db = core.database(self.path, self.demo)
        self.theme(self.get("theme", "System"))
        self.nav.show()
        self.menu_button.show()
        self.profile_button.show()
        if self.db.execute(
            "update sessions set state='recovered', included=0, x=case when x='[]' then '[null,null,null,null,null]' else x end where state='live'"
        ).rowcount:
            info(
                "Recovered checkpoints are in Sessions. Review them before including them in training."
            )
        for i in range(10, 16):
            self.nav.item(i).setHidden(self.get("simple") == "1")
        route = self.get("route", "0")
        saved = int(route) if route in map(str, range(len(routes))) else 0
        self.go(
            (0 if self.nav.item(saved).isHidden() else saved)
            if index is None
            else index
        )

    def get(self, k, d=""):
        a = self.db.execute("select v from settings where k=?", (k,)).fetchone()
        return a[0] if a else d

    def put(self, k, v):
        self.db.execute("insert or replace into settings values(?,?)", (k, str(v)))

    def go(self, i):
        if self.nav.currentRow() == i:
            self.page(i)
        else:
            self.nav.setCurrentRow(i)

    def rows(self):
        return self.db.execute(
            "select * from sessions where state!='live' order by id"
        ).fetchall()

    def runs(self):
        return [
            (i, t, json.loads(j))
            for i, t, j in self.db.execute("select * from runs order by id desc")
        ]

    def update_status(self):
        s = (
            banner
            if self.demo
            else self.name
            + "   /   "
            + (
                "Monitoring off"
                if not self.meter
                else (
                    "Paused"
                    if self.paused
                    else ("Recording • " if any(self.meter.flags) else "Timer only • ")
                    + self.activity[:35]
                )
                + "   "
                + duration(self.meter.seconds)
            )
        )
        self.quick.setVisible(bool(self.meter))
        self.quick.setText("Resume session" if self.paused else "Pause session")
        self.status.setText(s + ("   /   " + self.job if self.job else ""))

    def fit_page(self):
        panel = self.viewport_area.widget()
        if panel is None:
            return
        width = max(320, self.viewport_area.width() - 24)
        self.box.invalidate()
        panel.setMinimumHeight(
            max(self.box.minimumSize().height(), self.box.heightForWidth(width))
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "viewport_area"):
            self.fit_page()

    def page(self, i):
        self.render_page(i)
        QTimer.singleShot(0, self.fit_page)

    def render_page(self, i):
        if i < 0 or not self._db:
            return
        self.index = i
        self.put("route", i)
        self.update_status()
        self.clear(routes[i])
        rows = self.rows()
        usable = [r for r in rows if r["included"] and r["seconds"] >= 60]
        rated = [r for r in usable if r["rating"]]
        if i == 3 and self.demo:
            self.add(
                "Focus timers are available in personal profiles. The demonstration never starts tracking.",
                button("Choose a personal profile", self.welcome),
            )
            return
        if i in [0, 1, 3]:
            if not self.demo:
                if self.meter:
                    self.live = label("")
                    self.add(
                        self.live,
                        row(
                            button("Resume" if self.paused else "Pause", self.pause),
                            button("End & rate", self.end, True),
                            button("Cancel session", self.cancel),
                            button("Notes", self.notes),
                        ),
                    )
                else:
                    self.activityBox = combo(activities, self.get("activity"))
                    self.activityBox.setEditable(True)
                    self.activityBox.setCurrentText(self.get("activity", activities[0]))
                    self.activityBox.setAccessibleName("Activity")
                    self.add(
                        row(
                            self.activityBox,
                            button("Start session", self.start, True),
                            button("Review consent", lambda: self.go(17)),
                        )
                    )
                if i == 3:
                    self.add(
                        (
                            "Regular session in progress. End it and start a new session here to use Focus."
                            if self.meter and not self.focus
                            else "Focus uses active session minutes. A break pauses the session. Resume when ready."
                        ),
                        button("Change focus and break lengths", lambda: self.go(18)),
                        button(
                            "Toggle navigation",
                            lambda: self.nav.setVisible(self.nav.isHidden()),
                        ),
                    )
                    return
            else:
                self.add(
                    "Sensors disabled. Use Model Training to compare six methods on the same future sessions.",
                    button("Open model training", lambda: self.go(12), True),
                )
            if i == 1:
                self.add(
                    "Measurements are session averages. Pause before sensitive work. Very short key presses may be missed."
                )
                return
            self.add(
                row(
                    button("Focus", lambda: self.go(3)),
                    button("Tasks", lambda: self.go(5)),
                    button("Reports", lambda: self.go(16)),
                )
            )
        if i in [0, 4, 6, 7, 8]:
            self.add(
                f"{len(rows)} sessions     /     {sum(r['seconds'] for r in rows) / 3600:.1f} hours     /     {len(rated)} eligible ratings     /     Active model {self.get('model', '—') or '—'}"
            )
            if not rows:
                self.add(
                    "No history yet. Complete a session and optionally rate the workload from 1 to 5."
                )
                return
            if i in [0, 6]:
                self.add("RECENT WORK    /    minutes per session")
                for r in rows[-7:][::-1]:
                    self.bar(
                        r["stamp"][:16] + "   " + r["activity"],
                        r["seconds"] / 60,
                        max(z["seconds"] for z in rows) / 60,
                    )
            if i in [4, 7, 0]:
                self.add("SELF-REPORTED WORKLOAD    /    session counts")
                for n in range(1, 6):
                    self.bar(str(n), sum(r["rating"] == n for r in rated), len(rated))
                self.add(
                    "1–2 Low     •     3 Moderate     •     4–5 High     |     Training requires 30+ usable ratings."
                )
            if i in [4, 8]:
                base = [r for r in usable if r["id"] > int(self.get("reset", 0))]
                self.add(
                    "Rolling median and median absolute deviation • up to 30 sessions per group"
                )
                for group in ["All"] + sorted({r["activity"] for r in base}):
                    x = [
                        json.loads(r["x"])
                        for r in base
                        if group == "All" or r["activity"] == group
                    ][-30:]
                    self.add(group + "   /   " + str(len(x)))
                    for name, col in zip(lab.names, zip(*x)):
                        vals = [v for v in col if v is not None]
                        if len(vals) >= 3:
                            m = statistics.median(vals)
                            mad = statistics.median(abs(v - m) for v in vals)
                            self.add(
                                f"{name}    {m:.2f}   ± MAD {mad:.2f}    n={len(vals)}"
                            )
                        else:
                            self.add(name + "   •   calibrating")
                self.add(
                    button(
                        "Reset baseline from next session",
                        lambda: self.setting("reset", rows[-1]["id"]),
                    )
                )
        elif i in [2, 11]:
            self.history(rows)
        elif i == 5:
            self.tasks()
        elif i == 9:
            muted = float(self.get("mute", 0)) > time.time()
            self.add(
                "Suggestions are optional rules. No system settings change.",
                "Suggestions paused."
                if muted
                else (
                    "Consider a short break."
                    if self.meter and self.meter.seconds >= 1500
                    else "Review unfinished tasks."
                    if self.db.execute("select 1 from tasks where done=0").fetchone()
                    else "Rate your next session to support calibration."
                ),
                row(
                    button(
                        "Snooze 1 hour",
                        lambda: self.setting("mute", time.time() + 3600),
                    ),
                    button("Disable", lambda: self.setting("mute", 1e12)),
                    button("Enable", lambda: self.setting("mute", 0)),
                ),
            )
        elif i in [10, 12, 14]:
            self.training(rated)
        elif i in [13, 15]:
            self.compare(rows)
        elif i == 16:
            self.add(
                "Exported files may contain sensitive personal data. Store them privately.",
                button("Save session and evaluation PDF", self.pdf, True),
                button("Export all sessions as CSV", lambda: self.export(rows)),
                button("Save JSON snapshot", lambda: self.export(rows, True)),
            )
        elif i == 17:
            self.privacy()
        elif i == 18:
            self.settings()
        elif i == 19:
            self.add(
                "Start with Profiles → Explore demonstration mode → Model Training → Run comparison → Model Comparison → Explain.",
                "A dataset is a collection of rows. One completed session produces one row. Features are numeric inputs and the label is your own workload rating.",
                "Training finds associations in the first 80%. Evaluation checks the final 20%. Macro F1 averages class scores equally. A confusion matrix counts actual classes by row and predictions by column.",
                "Scores can be wrong, especially for new tasks. Repeated comparisons on the same holdout are exploratory.",
                "Pehle demo kholain. Har session ka aik record hai. Rating aap dete hain. Model sirf andaza lagata hai. Zyada typing ka matlab lazmi zyada bojh nahin.",
            )

    def bar(self, title, value, total):
        b = QProgressBar()
        b.setRange(0, 1000)
        b.setValue(round(value * 1000 / max(total, 0.001)))
        b.setTextVisible(False)
        b.setAccessibleName(title + " " + str(value))
        l = label(title)
        l.setFixedWidth(270)
        n = label(
            f"{value:g}"
            if isinstance(value, int)
            else (f"{value:.3f}" if total == 1 else f"{value:.1f}")
        )
        n.setFixedWidth(65)
        self.add(row(l, b, n))

    def setting(self, key, v):
        self.put(key, v)
        self.page(self.index)

    def privacy(self):
        if self.demo:
            self.add("Demonstration mode cannot collect input.")
            return
        if self.meter:
            self.add(
                "End this session before changing sensors.",
                button("Stop and save", self.end),
                button("Discard session", self.cancel),
            )
            return
        self.add(
            "Only after you press Start, Windows input is sampled about 25 times per second across apps. Short taps can be missed. Input text, titles and pointer paths are not saved. Notes and exclusion names are saved. Pause before entering sensitive information.",
            "Choose optional measurements. Leave all off for a timer only.",
        )
        flags = [
            QCheckBox(t)
            for t in [
                "Keyboard • press and backspace counts",
                "Mouse • travel and button counts",
                "Foreground window • changes only",
            ]
        ]
        for f, b in zip(flags, self.get("flags", "000")):
            f.setChecked(b == "1")
            self.add(f)
        exc = QLineEdit(self.get("exclude"))
        exc.setPlaceholderText("Excluded process names, e.g. notepad.exe, chrome.exe")
        consent = QCheckBox("I agree to this local collection during sessions I start.")

        def apply():
            if not consent.isChecked():
                return info("Confirm consent or return to Profiles.")
            bits = "".join(str(int(f.isChecked())) for f in flags)
            excluded = [v.strip().lower() for v in exc.text().split(",") if v.strip()]
            if any(not re.fullmatch(r'[^<>:"/\\|?*]+\.exe', v) for v in excluded):
                return info(
                    "Use executable names only, separated by commas, such as notepad.exe."
                )
            self.db.execute("begin")
            with self.db:
                self.put("flags", bits)
                self.put("exclude", ",".join(excluded))
                self.db.execute("insert into audit values(?,?)", (now(), bits))
            self.go(0)

        self.add(
            exc,
            consent,
            "Calibration needs at least three measured sessions. Training requires at least 30 rated sessions with adequate class coverage.",
            button("Save consent and choose activity", apply, True),
            "CONSENT HISTORY    /    keyboard, mouse, window • 1 = on",
        )
        for a, b in self.db.execute("select * from audit order by rowid desc limit 10"):
            self.add(a + "    " + b)

    def start(self):
        if self.demo or self.meter:
            return
        bits = self.get("flags")
        record = self.db.execute(
            "select event from audit order by rowid desc limit 1"
        ).fetchone()
        if not re.fullmatch("[01]{3}", bits) or (
            bits != "000" and (not record or record[0] != bits)
        ):
            return self.go(17)
        self.activity = self.activityBox.currentText().strip()[:70] or "Custom Activity"
        self.put("activity", self.activity)
        self.sid = self.db.execute(
            "insert into sessions(stamp,activity,seconds,x,state,included) values(?,?,0,'[]','live',0)",
            (now(), self.activity),
        ).lastrowid
        self.meter = core.Meter(
            [i == "1" for i in self.get("flags")],
            {s.strip() for s in self.get("exclude").split(",") if s.strip()},
        )
        self.paused = False
        self.focus = self.index == 3
        self.interval = int(self.get("focus", 25)) * 60
        self.break_length = self.get("break", "5")
        self.nextbreak = self.interval
        self.check = 0.0
        self.timer.start(40)
        self.page(self.index)

    def pause(self):
        if self.meter is None:
            return
        if self.paused:
            self.meter.rest += time.monotonic() - self.since
            self.meter.reset()
        else:
            self.since = time.monotonic()
            self.meter.reset()
        self.paused = not self.paused
        self.timer.start(250 if self.paused else 40)
        if self.paused:
            self.checkpoint()
        self.page(self.index)

    def notes(self):
        t = ask("Session notes or related task • avoid personal details")
        if t:
            self.db.execute("update sessions set notes=? where id=?", (t, self.sid))

    def checkpoint(self):
        if self.meter is None:
            return
        m = self.meter
        self.db.execute(
            "update sessions set x=?,seconds=?,rest=? where id=?",
            (
                json.dumps(m.values()),
                m.seconds,
                m.rest + (time.monotonic() - self.since if self.paused else 0),
                self.sid,
            ),
        )

    def tick(self):
        while not self.messages.empty():
            kind, v = self.messages.get()
            if kind == "analysis":
                self.job = None
                self.update_status()
                if not self.stop.is_set():
                    info(json.dumps(v, indent=2)[:1300])
                    path = save("json")
                    if path:
                        Path(path).write_text(json.dumps(v, indent=2), encoding="utf8")
                continue
            if kind == "progress":
                self.job = v
                self.update_status()
                continue
            self.job = None
            self.update_status()
            if kind == "error":
                info(v)
            elif v and not self.stop.is_set():
                self.db.execute("begin")
                with self.db:
                    self.db.executemany(
                        "insert into runs(title,recipe) values(?,?)",
                        [(self.title, json.dumps(a)) for a in v],
                    )
                if self.index in (10, 12, 14, 13, 15):
                    self.go(13)
                elif self.index == 18:
                    self.page(18)
            else:
                self.page(self.index)
        m = self.meter
        if not m:
            return
        if not self.paused:
            if not m.tick():
                self.pause()
                return
            if self.focus and m.seconds >= self.nextbreak:
                self.nextbreak += self.interval
                self.pause()
                info(
                    "Focus interval complete. Take a "
                    + self.break_length
                    + " minute break."
                )
                return
        if time.monotonic() > self.check:
            self.check = time.monotonic() + 1
            self.update_status()
            if not self.paused:
                self.checkpoint()
            if self.index in (0, 1, 3):
                self.live.setText(
                    "   •   ".join(
                        f"{a} {b:.2f}"
                        for a, b in zip(lab.names, m.values())
                        if b is not None
                    )
                    or "Timer only"
                )

    def end(self):
        if not self.paused:
            self.pause()
        self.checkpoint()
        self.db.execute(
            "update sessions set state='complete',included=1 where id=?", (self.sid,)
        )
        self.meter = None
        self.timer.start(250)
        self.go(2)
        self.rate(self.sid, new=True)

    def cancel(self):
        if not self.paused:
            self.pause()
        if confirm("Discard current session?"):
            self.db.execute("delete from sessions where id=?", (self.sid,))
            self.meter = None
            self.timer.start(250)
            self.go(0)

    def rate(self, sid, new=False):
        v, ok = QInputDialog.getItem(
            self,
            "Workload",
            "How demanding was this session?",
            [
                "Remove rating",
                "1 Very low",
                "2 Low",
                "3 Moderate",
                "4 High",
                "5 Very high",
            ],
            3,
            False,
        )
        if ok:
            self.db.execute(
                "update sessions set rating=? where id=?",
                (None if v.startswith("Remove") else int(v[0]), sid),
            )
            if not new:
                self.invalidate()
            self.page(self.index)

    def invalidate(self):
        if self.job:
            self.stop.set()
        self.db.execute("delete from runs")
        self.put("model", "")

    def history(self, rows):
        search = QLineEdit()
        search.setPlaceholderText("Filter by date, activity, rating or notes")
        table = QTableWidget(len(rows), 8)
        table.setHorizontalHeaderLabels(
            ["Date", "Activity", "Time", "Rating", "Use", "State", "Notes", "Feedback"]
        )
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setMinimumHeight(270)
        data = rows[::-1]
        for j, r in enumerate(data):
            for k, v in enumerate(
                [
                    r["stamp"],
                    r["activity"],
                    duration(r["seconds"]),
                    r["rating"] or "—",
                    "Yes" if r["included"] else "No",
                    r["state"],
                    r["notes"],
                    r["feedback"],
                ]
            ):
                table.setItem(j, k, QTableWidgetItem(str(v)))
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)

        def filter_rows(t):
            table.clearSelection()
            for j in range(len(data)):
                table.setRowHidden(
                    j,
                    t.lower()
                    not in " ".join(
                        cell.text()
                        for k in range(8)
                        if (cell := table.item(j, k)) is not None
                    ).lower(),
                )

        search.textChanged.connect(filter_rows)

        def action(a):
            if not table.selectedItems():
                return info("Select a session first.")
            r = data[table.currentRow()]
            sid = r["id"]
            if a == "Export":
                return self.export([r])
            if a == "Details":
                return info(
                    "\n".join(
                        f"{n}   {v}" for n, v in zip(lab.names, json.loads(r["x"]))
                    )
                    + "\nPaused "
                    + duration(r["rest"])
                )
            if a == "Feedback":
                t = ask(
                    "Optional productivity, difficulty, interruptions or effort notes",
                    r["feedback"],
                )
                if t:
                    self.db.execute(
                        "update sessions set feedback=? where id=?", (t, sid)
                    )
            else:
                if self.db.execute(
                    "select 1 from runs limit 1"
                ).fetchone() and not confirm(
                    "This edit clears saved models to prevent stale training data. Continue?"
                ):
                    return
                if a == "Rate":
                    return self.rate(sid)
                if a == "Delete":
                    if not confirm("Delete selected session?"):
                        return
                    self.db.execute("delete from sessions where id=?", (sid,))
                else:
                    self.db.execute(
                        "update sessions set included=1-included where id=?", (sid,)
                    )
                self.invalidate()
            self.page(self.index)

        self.add(
            search,
            table,
            row(
                *(
                    button(a, lambda a=a: action(a))
                    for a in [
                        "Details",
                        "Rate",
                        "Feedback",
                        "Include / exclude",
                        "Export",
                        "Delete",
                    ]
                )
            ),
            "Only included, rated sessions lasting at least one minute enter training. Missing selected measures exclude a row.",
        )
        if self.index == 11:
            self.add(button("Export dataset snapshot", lambda: self.export(rows, True)))
            if not self.demo:
                self.add(
                    button("Import my personal CSV into empty profile", self.import_csv)
                )

    def import_csv(self):
        if self.rows() or self.meter:
            return info("Use an empty profile to avoid duplicate or mixed histories.")
        path = QFileDialog.getOpenFileName(
            self, "Choose your own personal session export", "", "CSV (*.csv)"
        )[0]
        if not path or not confirm(
            "Confirm these are your own real sessions collected with consent. Demo files are rejected."
        ):
            return
        with open(path, encoding="utf-8-sig", newline="") as file:
            data = core.read_sessions(file)
        self.db.execute("begin")
        try:
            self.db.executemany(
                "insert into sessions(stamp,activity,seconds,x,rating,notes,feedback,included,state,rest) values(?,?,?,?,?,?,?,?,?,?)",
                data,
            )
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        self.go(11)

    def tasks(self):
        def change(i, a, title=""):
            if a == "Delete":
                if confirm("Delete this task?"):
                    self.db.execute("delete from tasks where id=?", (i,))
            elif a == "Toggle":
                self.db.execute("update tasks set done=1-done where id=?", (i,))
            else:
                t = ask("Task • include priority or due date if useful", title)
                if t:
                    self.db.execute(
                        "insert into tasks(title) values(?)"
                        if not i
                        else "update tasks set title=? where id=?",
                        (t,) if not i else (t, i),
                    )
            self.go(5)

        self.add(button("Add task", lambda: change(None, ""), True))
        for i, t, d in self.db.execute("select * from tasks order by done,id desc"):
            self.add(
                row(
                    label(("Done    " if d else "Open    ") + t),
                    button(
                        "Reopen" if d else "Complete", lambda i=i: change(i, "Toggle")
                    ),
                    button("Edit", lambda i=i, t=t: change(i, "Edit", t)),
                    button("Delete", lambda i=i: change(i, "Delete")),
                )
            )

    def training(self, rows):
        if self.index == 14:
            self.add("EXPERIMENT HISTORY   /   latest comparisons")
            history = self.db.execute(
                "select title,count(*) from runs group by title order by max(id) desc limit 8"
            ).fetchall()
            for title, count in history:
                self.add(f"{title}   •   {count} models")
            if not history:
                self.add("No completed experiments yet.")
        if self.index in (10, 14):
            self.add(
                "Exploratory analysis uses complete rows. Unusual observations do not indicate overload.",
                button(
                    "Cluster and flag unusual sessions", lambda: self.analysis(False)
                ),
            )
            if not self.demo:
                self.add(
                    "Independent study • select one consented personal CSV per participant. No pooled model is saved.",
                    button(
                        "Compare pooled and personal models",
                        lambda: self.analysis(True),
                    ),
                )
        self.add(
            "Personal experiment    /    "
            + str(len(rows))
            + " rated sessions • ordered by session ID",
            "Compare majority, logistic regression, decision tree, random forest, calibrated logistic and XGBoost. First 80% train, last 20% test. Repeated evaluation is exploratory.",
        )
        title = QLineEdit(self.get("study", "Workload comparison"))
        seed = QLineEdit(self.get("seed", "42"))
        title.setMaxLength(120)
        title.setAccessibleName("Study question or run name")
        seed.setAccessibleName("Random seed")
        self.add("Study question or run name", title, "Random seed", seed)
        flags = [QCheckBox(n) for n in lab.names]
        for f in flags:
            f.setChecked(True)
            self.add(f)

        def launch():
            if self.job:
                return info("An analysis is already running.")
            if not re.fullmatch("[0-9]{1,10}", seed.text().strip()):
                return info("Enter a whole-number seed.")
            s = int(seed.text())
            if not 0 <= s < 2**31:
                return info("Enter an integer from 0 to 2147483647.")
            if not title.text().strip():
                return info("Enter a study question or run name.")
            if not any(f.isChecked() for f in flags):
                return info("Select at least one measure.")
            self.put("seed", s)
            self.put("study", title.text())
            self.title = now() + " " + title.text()
            features = [j for j, f in enumerate(flags) if f.isChecked()]
            data = [(json.loads(r["x"]), r["rating"]) for r in rows]
            self.job = "Preparing"
            self.stop = threading.Event()
            self.update_status()

            def worker():
                try:
                    self.messages.put(
                        (
                            "done",
                            lab.experiment(
                                data,
                                features,
                                s,
                                self.stop.is_set,
                                lambda a: self.messages.put(("progress", a)),
                            ),
                        )
                    )
                except Exception as e:
                    self.messages.put(("error", str(e)))

            threading.Thread(target=worker, daemon=True).start()

        self.add(
            row(
                button("Run comparison", launch, True),
                button(
                    "Cancel after current model",
                    lambda: self.stop.set() if self.job else info("No active run."),
                ),
                button("Results", lambda: self.go(13)),
            )
        )

    def analysis(self, pooled):
        if self.job:
            return info("An analysis is already running.")
        if pooled:
            paths = QFileDialog.getOpenFileNames(
                self, "Select personal CSV files", "", "CSV (*.csv)"
            )[0]
            if not paths or not confirm(
                "Do you have consent for this analysis and one file per distinct participant?"
            ):
                return
            groups = []
            for path in paths:
                with open(path, encoding="utf-8-sig", newline="") as stream:
                    group = core.read_sessions(stream)
                    if group in groups:
                        raise ValueError("Duplicate participant file")
                    groups.append(group)
        else:
            x = [
                json.loads(r["x"])
                for r in self.rows()
                if r["included"]
                and r["seconds"] >= 60
                and None not in json.loads(r["x"])
            ]
        self.job = "Analyzing"
        self.stop = threading.Event()
        self.update_status()

        def worker():
            try:
                result = {
                    "source": banner if self.demo else "Personal",
                    "participant macro F1"
                    if pooled
                    else "descriptive patterns": lab.cohort(groups)
                    if pooled
                    else lab.explore(x),
                }
                self.messages.put(("analysis", result))
            except Exception as e:
                self.messages.put(("error", str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def compare(self, rows):
        runs = self.runs()
        if not runs:
            self.add(
                "No saved runs yet.", button("Model Training", lambda: self.go(12))
            )
            return
        select = combo([f"v{i}    {r['algorithm']}    {t[:45]}" for i, t, r in runs])
        select.setSizeAdjustPolicy(
            QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon
        )
        select.setAccessibleName("Model version")
        if self.index == 15:
            self.add(
                "Local changes compare one observation with training medians. Global importance uses three permutations on the holdout. Neither establishes cause."
            )
        for pos, (version, _, _) in enumerate(runs):
            if str(version) == self.get("model"):
                select.setCurrentIndex(pos)
        detail = label("")
        predict = label("")

        def show():
            _i, t, r = runs[select.currentIndex()]
            p = r["report"]
            detail.setText(
                f"{t}\nDataset {r['dataset']}   •   train {r['train']}   /   test {r['test']}   •   fit {r['seconds']:.3f}s   •   {r['ms']:.3f} ms/row\nAccuracy {p['accuracy']:.3f}    Balanced {r['balanced']:.3f}    Log loss {r['loss']:.3f}\nActual → predicted Low / Moderate / High\n"
                + "\n".join(
                    f"{k}    {v}     F1 {p[k]['f1-score']:.3f}"
                    for k, v in zip(lab.classes, r["matrix"])
                )
                + "\nPermutation importance • change in macro F1\n"
                + "    ".join(
                    f"{lab.names[j]} {v:+.3f}"
                    for j, v in zip(r["features"], r["importance"])
                )
            )
            predict.clear()
            self.fit_page()

        select.currentIndexChanged.connect(show)
        show()

        def explain():
            _i, _t, r = runs[select.currentIndex()]
            if not rows or not rows[-1]["included"] or rows[-1]["seconds"] < 60:
                return info(
                    "Latest session must be included and at least one minute long."
                )
            if self.meter and not self.paused:
                return info("Pause the active session before refitting a model.")
            if len(json.loads(rows[-1]["x"])) != 5 or any(
                json.loads(rows[-1]["x"])[j] is None for j in r["features"]
            ):
                return info("Incomplete session.")
            predict.setText(
                "Retrospective estimate • "
                + rows[-1]["stamp"]
                + " • "
                + rows[-1]["activity"]
                + " • "
                + now()
                + "\n"
                + lab.explain(r, json.loads(rows[-1]["x"]))
            )
            self.fit_page()

        self.add(
            select,
            detail,
            row(
                button("Explain latest session", explain, True),
                button(
                    "Set active version",
                    lambda: self.setting("model", runs[select.currentIndex()][0]),
                ),
                button("Export metrics", self.metrics),
            ),
            predict,
            "MACRO F1    /    newest comparison • select a version above for its details",
        )
        for i, t, r in runs[:6]:
            if t != runs[0][1] or r["dataset"] != runs[0][2]["dataset"]:
                break
            self.bar(
                "v" + str(i) + "   " + r["algorithm"],
                r["report"]["macro avg"]["f1-score"],
                1,
            )

    def settings(self):
        theme = combo(["Light", "Dark", "System"], self.get("theme", "System"))
        simple = QCheckBox("Simplified workspace • hide research tools")
        simple.setChecked(self.get("simple") == "1")
        f = QLineEdit(self.get("focus", "25"))
        b = QLineEdit(self.get("break", "5"))

        f.setAccessibleName("Focus minutes")
        b.setAccessibleName("Break minutes")

        def apply():
            if not all(
                re.fullmatch("[0-9]{1,3}", v.text()) and 1 <= int(v.text()) <= 240
                for v in [f, b]
            ):
                return info("Use 1 to 240 minutes.")
            self.put("theme", theme.currentText())
            self.theme(theme.currentText())
            self.put("simple", int(simple.isChecked()))
            self.put("focus", f.text())
            self.put("break", b.text())
            for i in range(10, 16):
                self.nav.item(i).setHidden(simple.isChecked())
            self.go(0)

        self.add(
            "Appearance",
            theme,
            simple,
            "Focus and break lengths in minutes • applies from next session",
            row(label("Focus"), f, label("Break"), b),
            button("Save preferences", apply, True),
        )
        if self.meter or self.job:
            self.add(
                "Backup and deletion are available when sessions and analyses have ended. Reopen Settings after a job finishes."
            )
            return

        def restore():
            p = QFileDialog.getOpenFileName(
                self, "Choose trusted personal backup", "", "Backup (*.bak)"
            )[0]
            if p and confirm(
                "Replace this profile with the selected backup and reset sensor permissions?"
            ):
                core.restore(self.db, p)
                self.welcome()

        def delete():
            if confirm(
                "Permanently remove this entire local profile and its saved models?"
            ):
                self.welcome()
                self.path.unlink()
                self.welcome()

        if not self.demo:
            self.add(
                button("Create private backup", self.backup),
                button("Restore personal backup", restore),
            )
        self.add(
            button("Reset demonstration" if self.demo else "Delete profile", delete)
        )

    def backup(self):
        p = save("bak")
        if p:
            core.backup(self.db, p)

    def export(self, rows, as_json=False):
        if not rows:
            return info("No sessions yet.")
        p = save("json" if as_json else "csv")
        if not p:
            return
        data = [
            dict(source=banner if self.demo else "Personal", **dict(r)) for r in rows
        ]
        if as_json:
            Path(p).write_text(json.dumps(data, indent=2), encoding="utf8")
        else:
            with open(p, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(data[0])
                for d in data:
                    writer.writerow(
                        [
                            "'" + v
                            if isinstance(v, str)
                            and v.lstrip().startswith(("=", "+", "-", "@"))
                            else v
                            for v in d.values()
                        ]
                    )

    def metrics(self):
        p = save("json")
        if p:
            Path(p).write_text(
                json.dumps(
                    {
                        "source": banner if self.demo else "Personal",
                        "runs": [
                            (i, t, {k: v for k, v in r.items() if k not in ["x", "y"]})
                            for i, t, r in self.runs()
                        ],
                    },
                    indent=2,
                ),
                encoding="utf8",
            )

    def pdf(self):
        p = save("pdf")
        if p:
            report(p, self.demo, self.rows(), self.runs())

    def closeEvent(self, event):
        self.timer.stop()
        if self.meter:
            if not self.paused:
                self.pause()
            self.checkpoint()
        if self.job:
            self.stop.set()
        if self._db:
            self.db.close()
            self._db = None
        self.meter = None
        event.accept()


def report(path, demo, rows, runs):
    from reportlab.pdfgen.canvas import Canvas

    c = Canvas(str(path))
    lines = [
        now(),
        str(len(rows)) + " sessions | chronological 80/20 | one profile",
        "Exploratory only. Ratings are subjective. No clinical interpretation.",
        "Version / algorithm / dataset / training n / test n / macro F1",
    ]
    for i, t, r in runs:
        lines.append(
            f"v{i}    {r['algorithm']}    {r['dataset']}    {r['train']}    {r['test']}    {r['report']['macro avg']['f1-score']:.3f}"
        )
    lines += ["Session start / activity / elapsed / workload"] + summary(
        rows
    ).splitlines()
    for n in range(0, len(lines), 39):
        c.setFillColorRGB(0.14, 0.33, 0.7)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(42, 790, "NeuroAdapt AI    /    Study report")
        c.setFont("Helvetica-Bold", 11)
        c.drawString(42, 760, banner if demo else "PERSONAL DATA")
        c.setFillColorRGB(0.1, 0.14, 0.2)
        c.setFont("Helvetica", 10)
        for j, line in enumerate(lines[n : n + 39]):
            c.drawString(42, 728 - 17 * j, line[:94])
        c.showPage()
    c.save()


if __name__ == "__main__":
    smoke = "--smoke" in sys.argv
    if smoke:
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        os.environ["QT_QPA_FONTDIR"] = os.path.join(os.environ["WINDIR"], "Fonts")
    app = QApplication(sys.argv)
    home = (
        Path(tempfile.mkdtemp())
        if smoke
        else Path(os.environ["LOCALAPPDATA"]) / "NeuroAdapt AI" / "Profiles"
    )
    home.mkdir(parents=True, exist_ok=True)
    lock = QLockFile(str(home / "app.lock"))
    if not lock.tryLock(100):
        info("Another copy is running or profiles are inaccessible.")
        sys.exit()
    win = App(home)

    def error(kind, e, tb):
        if win.meter:
            win.paused = True
            win.since = time.monotonic()
            win.update_status()
        info("Operation stopped. Check the input and available storage.\n" + str(e))

    if not smoke:
        sys.excepthook = error
    else:
        sys.excepthook = lambda *_: os._exit(3)
    win.show()
    if smoke:
        win.open("_demo")
        app.processEvents()
        stats = lab.explore([json.loads(r["x"]) for r in win.rows()])
        assert sum(stats["group_counts"]) == 120 and hasattr(core, "validate")
        result = lab.experiment(
            [(json.loads(r["x"]), r["rating"]) for r in win.rows()], list(range(5))
        )
        report(home / "demo.pdf", True, win.rows(), [])
        assert len(result) == 6 and "Model scores" in lab.explain(
            result[-1], json.loads(win.rows()[-1]["x"])
        )
        assert (home / "demo.pdf").read_bytes().startswith(b"%PDF")
        for i in range(len(routes)):
            win.go(i)
            app.processEvents()
            assert win.index == i
        win.welcome()
        win.open("Test")
        assert not win.rows() and not win.runs()
        win.put("flags", "000")
        win.go(0)
        win.start()
        win.tick()
        win.pause()
        win.checkpoint()
        assert (
            win.db.execute(
                "select count(*) from sessions where state='live'"
            ).fetchone()[0]
            == 1
        )
        win.close()
        lock.unlock()
        with sqlite3.connect(home / "Test.db") as check:
            assert check.execute("pragma integrity_check").fetchone()[0] == "ok"
            assert (
                json.loads(check.execute("select x from sessions").fetchone()[0])
                == [None] * 5
            )
        check.close()
    else:
        sys.exit(app.exec())
