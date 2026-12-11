import csv
import ctypes as c
import json
import math
import sqlite3
import time
from ctypes import wintypes as w
from pathlib import Path

import lab


def read_sessions(stream):
    reader = csv.DictReader(stream)
    header = reader.fieldnames
    if not header or len(header) != len(set(header)):
        raise ValueError("Missing or duplicated CSV columns.")
    return validate(list(reader))


def validate(rows):
    from datetime import datetime

    if not rows:
        raise ValueError("Empty export")
    result = []
    demo_vectors = {tuple(json.loads(row[3])) for row in lab.demo()}
    seen = set()
    expected = set(
        "source id stamp activity seconds x rating notes feedback included state rest".split()
    )
    if any(set(r) != expected or None in r.values() for r in rows):
        raise ValueError("Use the original complete CSV header and columns.")
    last = 0
    for r in sorted(rows, key=lambda a: int(a["id"])):
        x = json.loads(r["x"])
        duration = float(r["seconds"])
        rest = float(r["rest"])
        rating = int(r["rating"]) if r["rating"] else None
        datetime.strptime(r["stamp"], "%Y-%m-%d %H:%M:%S")
        if (
            r["source"] != "Personal"
            or int(r["id"]) <= last
            or not 0 <= duration < 1e8
            or not 0 <= rest < 1e8
            or r["state"] not in ("complete", "recovered")
            or r["included"] not in ("0", "1")
            or (rating is not None and rating not in range(1, 6))
            or not isinstance(x, list)
            or len(x) != 5
            or any(
                v is not None and (type(v) not in (float, int) or not 0 <= v < 1e10)
                for v in x
            )
            or (x[1] is not None and x[1] > 1)
        ):
            raise ValueError("Invalid, duplicate or non-personal session")
        key = (r["stamp"], duration, tuple(x))
        if key in seen or tuple(x) in demo_vectors:
            raise ValueError("Repeated session or known synthetic measurements.")
        if not r["activity"].strip() or len(r["activity"]) > 71:
            raise ValueError("Invalid activity")
        seen.add(key)
        last = int(r["id"])
        result.append(
            (
                r["stamp"],
                r["activity"],
                duration,
                json.dumps(x),
                rating,
                r["notes"],
                r["feedback"],
                int(r["included"]),
                r["state"],
                rest,
            )
        )
    return result


schema = """CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY,v TEXT);
CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY AUTOINCREMENT,stamp TEXT,activity TEXT,seconds REAL,x TEXT,rating INTEGER CHECK(rating BETWEEN 1 AND 5),notes TEXT DEFAULT '',feedback TEXT DEFAULT '',included INTEGER DEFAULT 1,state TEXT DEFAULT 'complete',rest REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY,title TEXT,done INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,recipe TEXT);
CREATE TABLE IF NOT EXISTS audit(stamp TEXT,event TEXT);
PRAGMA user_version=1;"""


def database(path, synthetic=False):
    new = not Path(path).exists()
    if not new and Path(path).stat().st_size == 0:
        raise ValueError("Empty database. Restore a private backup into a new profile.")
    db = sqlite3.connect(path, isolation_level=None)
    try:
        db.row_factory = sqlite3.Row
        db.execute("pragma trusted_schema=off")
        db.execute("pragma secure_delete=on")
        source = "demo" if synthetic else "personal"
        if new:
            db.executescript("BEGIN;" + schema)
            db.execute("insert into settings values('source',?)", (source,))
            if synthetic:
                db.executemany(
                    "insert into sessions(stamp,activity,seconds,x,rating) values(?,?,?,?,?)",
                    lab.demo(),
                )
            db.commit()
        else:
            if (
                db.execute("pragma user_version").fetchone()[0] != 1
                or db.execute("select v from settings where k='source'").fetchone()
                is None
                or db.execute("select v from settings where k='source'").fetchone()[0]
                != source
            ):
                raise ValueError("Incompatible database or wrong data source")
        return db
    except Exception:
        db.close()
        if new:
            Path(path).unlink(missing_ok=True)
        raise


def check_destination(db, path):
    original = Path(db.execute("pragma database_list").fetchone()[2])
    if original.resolve() == Path(path).resolve() or (
        Path(path).exists() and original.samefile(path)
    ):
        raise ValueError("Choose a different file from the open database.")


def backup(db, path):
    check_destination(db, path)
    dest = sqlite3.connect(path)
    try:
        db.backup(dest)
    finally:
        dest.close()


def restore(db, path):
    check_destination(db, path)
    src = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)
    try:
        if (
            src.execute("pragma integrity_check").fetchone()[0] != "ok"
            or src.execute("select v from settings where k='source'").fetchone()[0]
            != "personal"
            or src.execute("pragma user_version").fetchone()[0] != 1
        ):
            raise ValueError("Invalid personal backup")
        for table in ["sessions", "settings", "audit", "tasks", "runs"]:
            if list(src.execute("pragma table_info(" + table + ")")) != [
                tuple(z) for z in db.execute("pragma table_info(" + table + ")")
            ]:
                raise ValueError("Incompatible backup")
        if src.execute(
            "select count(*) from sqlite_master where type in ('trigger','view')"
        ).fetchone()[0]:
            raise ValueError("Unexpected database objects")
        staged = sqlite3.connect(":memory:")
        try:
            src.backup(staged)
            staged.execute(
                "delete from settings where k in ('flags','exclude','route')"
            )
            staged.execute("insert into settings values('route','17')")
            staged.execute(
                "insert into audit values(datetime('now','localtime'),'000')"
            )
            staged.commit()
            staged.backup(db)
        finally:
            staged.close()
    finally:
        src.close()


def features(counts, seconds, flags):
    keys, back, distance, clicks, switches = counts
    rate = 60 / max(seconds, 0.001)
    return [
        round(v, 4) if ok else None
        for v, ok in zip(
            [
                keys * rate,
                back / max(keys, 1),
                distance * rate,
                clicks * rate,
                switches * rate,
            ],
            [flags[0], flags[0] and keys, flags[1], flags[1], flags[2]],
        )
    ]


class Meter:
    def __init__(self, flags, excluded):
        self.flags = flags
        self.excluded = excluded
        self.seconds = self.rest = 0.0
        self.counts: list[float] = [0] * 5
        self.reset()

    def reset(self):
        self.last = time.monotonic()
        self.down = None
        self.pos = None
        self.window = None

    def sample(self, dt, window, keys, point):
        self.seconds += dt
        if self.down is not None:
            pressed = keys - self.down
            self.counts[0] += sum(i >= 8 for i in pressed)
            self.counts[1] += int(8 in pressed)
            self.counts[3] += sum(i < 8 for i in pressed)
        if self.pos and point:
            self.counts[2] += math.dist(self.pos, point)
        if self.window and window != self.window:
            self.counts[4] += 1
        self.down = keys
        self.pos = point
        self.window = window

    def tick(self):
        now = time.monotonic()
        dt = now - self.last
        self.last = now
        if dt > 2:
            return False
        if not any(self.flags):
            self.seconds += dt
            return True
        u = c.windll.user32
        u.GetForegroundWindow.restype = w.HWND
        hwnd = u.GetForegroundWindow()
        if not hwnd:
            return False
        if self.excluded:
            pid = w.DWORD()
            u.GetWindowThreadProcessId(w.HWND(hwnd), c.byref(pid))
            k = c.windll.kernel32
            k.OpenProcess.restype = w.HANDLE
            handle = k.OpenProcess(4096, False, pid.value)
            if not handle:
                return False
            buf = c.create_unicode_buffer(1024)
            size = w.DWORD(1024)
            try:
                if (
                    not k.QueryFullProcessImageNameW(
                        w.HANDLE(handle), 0, buf, c.byref(size)
                    )
                    or Path(buf.value).name.lower() in self.excluded
                ):
                    return False
            finally:
                k.CloseHandle(w.HANDLE(handle))
        key, mouse, app = self.flags
        held = {
            i
            for i in (list(range(8, 224)) if key else []) + ([1, 2, 4] if mouse else [])
            if i not in (160, 161, 162, 163, 164, 165) and u.GetAsyncKeyState(i) & 32768
        }
        p = w.POINT()
        if mouse and not u.GetCursorPos(c.byref(p)):
            return False
        if u.GetForegroundWindow() != hwnd:
            if self.excluded:
                return False
            self.reset()
            return True
        self.sample(dt, hwnd if app else None, held, (p.x, p.y) if mouse else None)
        return True

    def values(self):
        return features(self.counts, self.seconds, self.flags)
