# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent component study. Generate an editable scene without rendering."""

import sys
from pathlib import Path
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bank, studio, hall, trees, peach, lotus, fish, water, lookdev


def main(dst):
    if dst.suffix != ".blend" or dst.exists():
        raise ValueError("Choose a new .blend path")
    cfg = dict(
        eye=(0, -4, 2), aim=(0, 0, 0), lens=45, sun=(-0.75, -0.45, 0.62), exposure=-0.65
    )
    s = studio.prepare(cfg, 32, 1920)
    s.frame_start = 1
    s.frame_end = 144
    times = range(1, 146, 4)
    lookdev.sky(s, 1, 144)
    water.pond(1, 144, span=32, depth=0.68, wakes=[((0, -0.28), 65)])
    bank.make(times)
    broadleaf = trees.make((-4, 5, 0.20), times)
    willow = trees.make((5, 5, 0.20), times, willow=True, seed=8702, side=1)
    for trunk in (broadleaf[0], willow[0]):
        trunk["support"] = "岸"
    peach.make((0.5, 4, 0.20), times, shoots=6)
    lotus.make((-0.14, -0.01, -0.68), times)
    fish.school(
        1,
        144,
        [
            (
                0.49,
                0.14,
                0xED5915,
                0.24,
                -1.12,
                -0.5,
                -0.34,
                -0.16,
                0.6,
                -0.37,
                1.18,
                -0.52,
            ),
            (
                0.42,
                0.19,
                0xC93311,
                0.67,
                1.13,
                -0.62,
                0.58,
                -0.84,
                -0.72,
                -0.4,
                -1.16,
                -0.77,
            ),
        ],
    )
    for obj in s.objects:
        if obj.type == "MESH":
            obj["study_group"] = next((key for key,prefix in [
                ("water",("水面",)), ("fish",("游鱼",)), ("lotus",("花冠","花丝与花药","莲 ·")),
                ("peach",("桃树",)), ("trees",("垂柳","阔叶"))] if obj.name.startswith(prefix)), "shore")
    shots = [
        ("荷花", (0.35, -1.10, 0.9), (0, 0, 0.32), 70),
        ("游鱼", (0, -1.08, 2.18), (0, -0.46, -0.13), 36),
        ("桃枝", (0.15, 1.02, 2.61), (0.304, 1.751, 2.387), 70),
        ("林木", (1, -16, 3.4), (0, 4, 4.35), 31),
    ]
    for i, (name, eye, aim, lens) in enumerate(shots):
        first = 1 + 36 * i
        cam = studio.link_obj(bpy.data.cameras.new(name), name, eye) if i else s.camera
        cam.name = name
        cam["study_subject"] = ["lotus","fish","peach","trees"][i]
        hall.track(cam, eye, aim, lens, first, first + 35)
        s.timeline_markers.new(name, frame=first).camera = cam
    s.render.filepath = "//frames/"
    s.render.use_stamp_filename = False
    s.frame_set(18)
    bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True, copy=True)


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
