# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 FelixWeekly
"""Offline reminder scheduling, configuration and the independent desk clock."""

import json
import tempfile
import time
from pathlib import Path

__version__ = "2.0.0"

DEFAULT_CONFIG = {
    "small_interval_minutes": 20,
    "big_interval_minutes": 120,
    "forced_break_seconds": 60,
    "widget_enabled": False,
    "widget_pinned": True,
    "widget_position": None,
}


def positive_int(value):
    if isinstance(value, bool):
        raise ValueError
    number = int(str(value).strip())
    if number <= 0:
        raise ValueError
    return number


def load_config(path):
    config = DEFAULT_CONFIG.copy()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return config
    if not isinstance(data, dict):
        return config
    for key in ("small_interval_minutes", "big_interval_minutes", "forced_break_seconds"):
        try:
            config[key] = positive_int(data.get(key))
        except ValueError:
            pass
    if config["big_interval_minutes"] <= config["small_interval_minutes"]:
        for key in ("small_interval_minutes", "big_interval_minutes"):
            config[key] = DEFAULT_CONFIG[key]
    for key in ("widget_enabled", "widget_pinned"):
        if type(data.get(key)) is bool:
            config[key] = data[key]
    pos = data.get("widget_position")
    if isinstance(pos, list) and len(pos) == 2 and all(type(n) is int and abs(n) < 2**30 for n in pos):
        config["widget_position"] = pos
    return config


def format_time(seconds, hours=False):
    minutes, sec = divmod(max(0, seconds), 60)
    if hours:
        hour, minutes = divmod(minutes, 60)
        return f"{hour:02d}:{minutes:02d}:{sec:02d}"
    return f"{minutes:02d}:{sec:02d}"


class SubClock:
    def __init__(self):
        self.mode = "stopwatch"
        self.minutes = 15
        self.elapsed = 0.0
        self.started = None

    def reset(self):
        self.elapsed = 0.0
        self.started = None

    def elapsed_at(self, now):
        return self.elapsed if self.started is None else self.elapsed + now - self.started

    def seconds(self, now):
        elapsed = int(self.elapsed_at(now))
        return elapsed if self.mode == "stopwatch" else max(0, self.minutes*60 - elapsed)

    def start(self, now):
        if self.started is None:
            if self.mode == "countdown" and self.seconds(now) == 0:
                self.reset()
            self.started = now

    def pause(self, now):
        self.elapsed = self.elapsed_at(now)
        self.started = None


def save_config(path, config):
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".tmp",
                                         dir=path.parent, delete=False) as temp:
            tmp_path = Path(temp.name)
            json.dump(config, temp, ensure_ascii=False, indent=2)
        tmp_path.replace(path)
    finally:
        if tmp_path:
            tmp_path.unlink(missing_ok=True)


class ReminderSession:
    """One reminder schedule and a separately controlled clock.

    All time arguments are monotonic seconds. A formal break takes priority
    when both deadlines expire together. A UI preview does not call poll or
    finish_break on behalf of the preview.
    """

    def __init__(self, config):
        self.config = config
        self.clock = SubClock()
        self.running = self.in_break = False
        self.small_due = self.big_due = 0.0

    def reset_deadlines(self, now):
        self.small_due = now + self.config["small_interval_minutes"]*60
        self.big_due = now + self.config["big_interval_minutes"]*60

    def start(self, now):
        self.reset_deadlines(now)
        self.running = True
        self.in_break = False

    def stop(self):
        self.running = self.in_break = False

    def poll(self, now):
        if not self.running or self.in_break:
            return None
        if now >= self.big_due:
            self.in_break = True
            return "break"
        if now >= self.small_due:
            self.small_due = now + self.config["small_interval_minutes"]*60
            return "small"
        return None

    def finish_break(self, now):
        if self.in_break:
            self.in_break = False
            if self.running:
                self.reset_deadlines(now)


def run_console():
    """Run the scheduler without desktop or artwork dependencies."""
    config = load_config(Path(__file__).resolve().with_name("config.json"))
    session = ReminderSession(config)
    session.start(time.monotonic())
    print(f"Rest Reminder {__version__} · 小提醒每 {config['small_interval_minutes']} 分钟，"
          f"大提醒每 {config['big_interval_minutes']} 分钟。按 Ctrl+C 退出。", flush=True)
    try:
        while True:
            time.sleep(max(0, min(session.small_due, session.big_due) - time.monotonic()))
            notice = session.poll(time.monotonic())
            if notice == "small":
                print("小提醒 · 抬起头，看看远处，给眼睛留 20 秒。", flush=True)
            elif notice == "break":
                seconds = config["forced_break_seconds"]
                print(f"休息时间 · 起身走动 {seconds} 秒。", flush=True)
                time.sleep(seconds)
                session.finish_break(time.monotonic())
                print("休息结束，新的一轮计时已开始。", flush=True)
    except KeyboardInterrupt:
        session.stop()


if __name__ == "__main__":
    run_console()
