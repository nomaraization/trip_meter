# SPDX-FileCopyrightText: 2026 Shuji Togawa
# SPDX-License-Identifier: BSD-3-Clause

from math import dist, isfinite


class TripMeter:
    def __init__(self, max_step_m):
        if not isfinite(max_step_m) or max_step_m < 0.0:
            raise ValueError("max_step_m must be finite and non-negative")
        self.max_step_m = max_step_m
        self.reset()

    def reset(self):
        self.previous = None
        self.total_m = 0.0
        self.lap_m = 0.0
        self.lap_number = 0
        self.rejected_steps = 0

    def update(self, x, y, frame_id):
        if not isfinite(x) or not isfinite(y):
            return False

        previous = self.previous
        self.previous = (x, y, frame_id)
        if previous is None or previous[2] != frame_id:
            return True

        step_m = dist(previous[:2], (x, y))
        if not isfinite(step_m) or 0.0 < self.max_step_m < step_m:
            self.rejected_steps += 1
            return False

        self.total_m += step_m
        self.lap_m += step_m
        return True

    def finish_lap(self):
        self.lap_number += 1
        result = self.lap_number, self.lap_m, self.rejected_steps
        self.lap_m = 0.0
        self.rejected_steps = 0
        return result
