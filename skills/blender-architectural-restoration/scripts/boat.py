# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Animate a dedicated empty at the waterline. Local +X points toward the bow."""

from math import sin, tau


def rock(pivot, first, last, fps=24, heave=0.018, roll=0.012, pitch=0.006):
    if pivot.animation_data or pivot.type != "EMPTY" or last <= first or fps <= 0:
        raise ValueError("Use a fresh empty and a valid time range")
    if pivot.rotation_mode in ("QUATERNION", "AXIS_ANGLE"):
        raise ValueError("Use an Euler pivot")
    height = pivot.location.z
    x, y = pivot.rotation_euler[:2]
    for frame in sorted({*range(first, last, max(1, round(fps / 6))), last}):
        t = tau * frame / fps
        pivot.location.z = height + heave * sin(t / 3.7)
        pivot.rotation_euler.x = x + roll * sin(t / 4.6 + 0.8)
        pivot.rotation_euler.y = y + pitch * sin(t / 3.7 + 1.3)
        pivot.keyframe_insert("location", frame=frame, index=2)
        for i in (0, 1):
            pivot.keyframe_insert("rotation_euler", frame=frame, index=i)
