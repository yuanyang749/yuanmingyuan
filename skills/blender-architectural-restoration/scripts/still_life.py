# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Freestanding lacquered console and a celadon vase. Modern study, no historical attribution."""

import sys
from pathlib import Path
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio, hall, framing
from joinery import Mesh, create_finish


def main(dst):
    if dst.exists() or dst.suffix != ".blend":
        raise ValueError("Choose a new .blend path")
    cfg = dict(
        eye=(1.33, -3.33, 1.62),
        aim=(0, 0, 0.59),
        lens=58,
        sun=(-0.82, -0.55, 0.65),
        exposure=-0.62,
    )
    s = studio.prepare(cfg, 48, 1920)
    s.frame_start, s.frame_end = 1, 144
    create_finish(
        "漆木",
        ("22110a", "512416", "883c1e"),
        (9, 94, 77),
        (0.24, 0.42),
        coat=0.25,
        bump=0.00013,
    )
    create_finish(
        "立柱",
        ("22110a", "512416", "883c1e"),
        (99, 87, 6),
        (0.24, 0.42),
        coat=0.25,
        bump=0.00013,
    )
    create_finish(
        "铜线", ("81461f", "cd924c", "e9c985"), (32, 34, 37), (0.25, 0.39), metal=0.88
    )
    create_finish(
        "青釉",
        ("418782", "89b6a5", "c9d1b5"),
        (8, 9, 8),
        (0.16, 0.24),
        coat=0.53,
        bump=0.00006,
    )
    studio.mat("灰墙", "bfb69e", 0.88, 7, 0.001)
    studio.mat("地面", "796451", 0.7, 9, 0.002)
    m = Mesh()
    m.box("漆木", 0, 0, 0.785, 1.66, 0.55, 0.05)
    m.box("铜线", 0, 0, 0.759, 1.62, 0.52, 0.005)
    m.box("漆木", 0, 0, 0.744, 1.6, 0.51, 0.026)
    for side in (-1, 1):
        y = 0.197 * side
        m.box("漆木", 0, y, 0.69, 1.4, 0.044, 0.082)
        m.box("铜线", 0, y + side * 0.022, 0.683, 1.33, 0.002, 0.003)
        m.box("漆木", 0.713 * side, 0, 0.69, 0.045, 0.38, 0.082)
        m.box("漆木", 0.713 * side, 0, 0.21, 0.042, 0.37, 0.035)
        for x in (-0.713, 0.713):
            m.box("立柱", x, y, 0.375, 0.064, 0.064, 0.75)
            m.box("铜线", x, y, 0.048, 0.066, 0.066, 0.015)
            for j in range(3):
                w = 0.05 + 0.061 * j
                m.box(
                    "漆木",
                    x - (w * 0.5 + 0.032) * (1 if x > 0 else -1),
                    y,
                    0.569 + 0.032 * j,
                    w,
                    0.043,
                    0.032,
                )
    table = m.finish("长案", bevel=0.003)
    table["study_group"] = "table"
    m = Mesh()
    profile = [
        (0, 0.062),
        (0.012, 0.064),
        (0.017, 0.06),
        (0.025, 0.073),
        (0.046, 0.093),
        (0.076, 0.109),
        (0.11, 0.117),
        (0.138, 0.117),
        (0.166, 0.11),
        (0.19, 0.096),
        (0.212, 0.073),
        (0.23, 0.045),
        (0.243, 0.032),
        (0.258, 0.027),
        (0.304, 0.027),
        (0.321, 0.03),
        (0.331, 0.037),
        (0.336, 0.037),
        (0.336, 0.032),
        (0.319, 0.025),
        (0.284, 0.022),
        (0.255, 0.023),
        (0.229, 0.034),
        (0.188, 0.086),
        (0.12, 0.103),
        (0.06, 0.09),
        (0.022, 0.05),
        (0.022, 0),
    ]
    m.lathe("青釉", 0, 0, 0, profile, 96)
    m.lathe(
        "铜线",
        0,
        0,
        0,
        [(0.33, 0.0366), (0.332, 0.0376), (0.335, 0.0376), (0.337, 0.0367)],
        96,
    )
    vase = m.finish("青釉瓶", (0, 0, 0.81))
    vase["study_group"] = "vase"
    vase["support"] = table.name
    m = Mesh()
    m.box("地面", 0, 0, -0.05, 12, 12, 0.10)
    m.box("灰墙", 0, 1.1, 2, 12, 0.10, 4.1)
    m.finish("展室")["study_group"] = "room"
    for i, (eye, aim, lens, subject) in enumerate(
        [
            (cfg["eye"], cfg["aim"], 58, "table"),
            ((0.45, -1.28, 1.36), (0, 0, 0.972), 81, "vase"),
        ]
    ):
        cam = (
            s.camera
            if not i
            else studio.link_obj(bpy.data.cameras.new("瓶"), "瓶", eye)
        )
        cam.name = ("长案", "青釉瓶特写")[i]
        cam.data.clip_start = 0.01
        cam["study_subject"] = subject
        first = 1 + 72 * i
        cam.data.lens = lens
        studio.look(cam, aim)
        lens = framing.fit(s, cam, [vase] if i else [table, vase])
        hall.track(cam, eye, aim, lens, first, first + 71)
        s.timeline_markers.new(cam.name, frame=first).camera = cam
    lamp = bpy.data.lights.new("柔光", "AREA")
    lamp.energy = 52
    lamp.size = 1.2
    studio.look(studio.link_obj(lamp, "柔光", (1, -1, 2)), (0, 0, 0.95))
    s.frame_set(36)
    s.render.filepath = "//frames/"
    s.render.use_stamp_filename = False
    bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True, copy=True)


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
