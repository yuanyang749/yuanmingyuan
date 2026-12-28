# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Procedural bank for a pond with its water plane at zero."""

from math import sin, cos
from random import Random
from studio import Batch, mat, V
import wind


def make(times, seed=73):
    r = Random(seed).uniform
    soil = Batch(
        {
            "soil": mat("土岸", "514631", 0.83, 8, 0.032),
        }
    )
    grass = Batch(
        {
            i: mat("岸草" + str(i), color, 0.63, 0, foliage=True)
            for i, color in enumerate(["667737", "889c44", "364c22"])
        }
    )
    soil.box("soil", 0, 18, -0.39, 64, 28, 0.82)
    for j, color in enumerate(["465132", "627364", "849590"]):
        hills = Batch({0: mat("远山" + str(j), color, 0.94, 1, 0.04)})
        prev = None
        for i in range(401):
            x = i * 0.21 - 42
            h = (
                1.9
                + 1.4 * j
                + 0.9 * sin(0.36 * x + j * 2)
                + 0.29 * cos(0.74 * x)
                + r(-0.031, 0.031)
            )
            row = [
                V((x, 9 + 6 * j + u * 6, h * (u**1.25) + 0.14 * sin(2 * x + u) * u))
                for u in (0, 0.3, 0.6, 0.8, 1)
            ]
            if prev:
                for a, b, c, d in zip(prev, row, row[1:], prev[1:]):
                    hills.quad(0, a, b, c, d)
            prev = row
        ridge = hills.finish("山脊")
        for polygon in ridge.data.polygons:
            polygon.use_smooth = True
    prev = None
    for i in range(321):
        x = i * 0.2 - 32
        y = 2.83 + 0.28 * sin(1.7 * x) + 0.22 * cos(0.78 * x) + r(-0.07, 0.07)
        row = [
            V((x, y + d, h))
            for d, h in [(-0.45, -0.71), (0, 0.08), (0.32, 0.2), (4, 0.2), (9, 0.02)]
        ]
        if prev:
            for a, b, c, d in zip(prev, row, row[1:], prev[1:]):
                soil.quad("soil", a, b, c, d)
        prev = row
        if abs(x) > 13:
            continue
        for _ in range(40):
            d = r(-0.24, 2.1)
            p = V((x + r(-0.10, 0.1), y + d, min(0.185, 0.055 + 0.38 * d)))
            for k in range(6):
                a = k * 2.4 + r(-0.5, 0.5)
                v = V((cos(a), sin(a), 0))
                w = V((-v.y, v.x, 0)) * r(0.006, 0.024)
                h = r(0.10, 0.54)
                m = p + v * 0.19 * h + V((0, 0, 0.63 * h))
                e = p + v * 0.47 * h + V((0, 0, h))
                grass.push(
                    k % 3, [p - w, p + w, m + w, m - w, e], [(0, 1, 2, 3), (3, 2, 4)]
                )
    soil.finish("岸")
    o = grass.finish("草丛")
    xyz = wind.coords(o.data)
    xyz[:, 2] = (xyz[:, 2] - xyz[::5, 2].repeat(5)) * 7
    wind.tree(o, xyz, times)
