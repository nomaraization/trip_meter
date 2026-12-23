# SPDX-FileCopyrightText: 2026 Shuji Togawa
# SPDX-License-Identifier: BSD-3-Clause

import unittest

from trip_meter.meter import TripMeter


class TripMeterTest(unittest.TestCase):
    def test_path_distance_and_laps(self):
        meter = TripMeter(0.0)
        for x, y in [(0, 0), (3, 0), (3, 4), (3, 4)]:
            meter.update(x, y, "odom")
        self.assertEqual(meter.finish_lap(), (1, 7.0, 0))
        meter.update(4, 4, "odom")
        self.assertEqual(meter.finish_lap(), (2, 1.0, 0))
        self.assertEqual(meter.total_m, 8.0)

    def test_jump_reanchors_and_is_counted_for_lap(self):
        meter = TripMeter(2.0)
        meter.update(0, 0, "odom")
        self.assertFalse(meter.update(50, 0, "odom"))
        self.assertTrue(meter.update(52, 0, "odom"))
        self.assertEqual(meter.finish_lap(), (1, 2.0, 1))
        self.assertEqual(meter.finish_lap(), (2, 0.0, 0))

    def test_invalid_position_frame_change_and_reset(self):
        meter = TripMeter(0.0)
        meter.update(0, 0, "odom")
        self.assertFalse(meter.update(float("nan"), 0, "odom"))
        meter.update(1, 0, "odom")
        meter.update(100, 0, "map")
        meter.update(102, 0, "map")
        self.assertEqual(meter.total_m, 3.0)
        meter.reset()
        meter.update(200, 0, "map")
        self.assertEqual(meter.total_m, 0.0)
        self.assertEqual(meter.finish_lap(), (1, 0.0, 0))

    def test_invalid_limit(self):
        for limit in (-1.0, float("inf"), float("nan")):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                TripMeter(limit)
