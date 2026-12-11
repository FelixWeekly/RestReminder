# SPDX-License-Identifier: GPL-3.0-only
import json
import tempfile
import unittest
from pathlib import Path

from reminder_core import DEFAULT_CONFIG, ReminderSession, SubClock, load_config, save_config


class ReminderTests(unittest.TestCase):
    def test_small_reminder_leaves_big_deadline_intact(self):
        session = ReminderSession(DEFAULT_CONFIG.copy())
        session.start(10)
        self.assertIsNone(session.poll(1209))
        self.assertEqual(session.poll(1210), "small")
        self.assertEqual(session.small_due, 2410)
        self.assertEqual(session.big_due, 7210)
        self.assertIsNone(session.poll(1210))

    def test_break_takes_priority_and_resets_both_deadlines_on_return(self):
        session = ReminderSession(DEFAULT_CONFIG.copy())
        session.start(0)
        self.assertEqual(session.poll(7200), "break")
        self.assertIsNone(session.poll(7259))
        session.finish_break(7260)
        self.assertEqual((session.small_due, session.big_due), (8460, 14460))
        session.stop()
        self.assertIsNone(session.poll(15000))

    def test_finishing_a_preview_does_not_reset_a_live_schedule(self):
        session = ReminderSession(DEFAULT_CONFIG.copy())
        session.start(10)
        session.finish_break(40)
        self.assertEqual((session.small_due, session.big_due), (1210, 7210))

    def test_clock_is_independent_of_reminders_and_resumes_after_pause(self):
        session = ReminderSession(DEFAULT_CONFIG.copy())
        session.clock.start(0)
        session.start(10)
        session.stop()
        session.clock.pause(35)
        self.assertEqual(session.clock.seconds(90), 35)
        session.clock.start(100)
        self.assertEqual(session.clock.seconds(105), 40)

    def test_elapsed_countdown_can_restart(self):
        clock = SubClock()
        clock.mode = "countdown"
        clock.minutes = 5
        clock.start(0)
        clock.pause(301)
        self.assertEqual(clock.seconds(301), 0)
        clock.start(320)
        self.assertEqual(clock.seconds(321), 299)

    def test_config_round_trip_and_invalid_interval_recovery(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "config.json"
            self.assertEqual(load_config(path), DEFAULT_CONFIG)
            config = dict(DEFAULT_CONFIG, small_interval_minutes=15, widget_position=[12, 34])
            save_config(path, config)
            self.assertEqual(load_config(path), config)
            path.write_text(json.dumps(dict(config, big_interval_minutes=5)), encoding="utf-8")
            recovered = load_config(path)
            self.assertEqual(recovered["small_interval_minutes"], 20)
            self.assertEqual(recovered["big_interval_minutes"], 120)
            self.assertEqual(recovered["widget_position"], [12, 34])
