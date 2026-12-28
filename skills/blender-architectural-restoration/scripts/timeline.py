# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Frame boundaries are inclusive. Keep baked data and random seeds fixed on replay."""


def shots(scene):
    a, b = scene.frame_start, scene.frame_end
    starts = sorted(
        {
            a,
            *(
                m.frame
                for m in scene.timeline_markers
                if m.camera and a <= m.frame <= b
            ),
        }
    )
    return [(first, stop - 1) for first, stop in zip(starts, starts[1:] + [b + 1])]


def samples(scene, selection):
    if selection == "mid":
        return [(a + b) // 2 for a, b in shots(scene)]
    if selection == "check":
        return sorted({f for a, b in shots(scene) for f in (a, (a + b) // 2, b)})
    frames = list(dict.fromkeys(int(v) for v in selection.split(",")))
    if not all(scene.frame_start <= f <= scene.frame_end for f in frames):
        raise ValueError("Frame outside scene range")
    return frames


def clock(scene, frame):
    return (frame - scene.frame_start) * scene.render.fps_base / scene.render.fps
