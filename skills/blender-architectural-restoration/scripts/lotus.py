# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
import random, wind, numpy as np
from math import sin, cos, tau, pi, sqrt
from studio import V, mesh, mat, link_obj, rgb


def make(at, times, seed=414):
    from joinery import Mesh
    from mathutils import Euler

    rng = random.Random(seed)
    rand = rng.uniform
    top = V((0.14, 0.01, 0.98))
    rot = Euler((0.31, 0.16, 0.1)).to_matrix()

    def world(p):
        return top + rot @ V(p)

    m = mat("晓 · 透光丝脉", "ffffff", 0.46, 0, vertex=True, foliage=True)
    v = []
    faces = []
    colors = []
    for layer, (count, L, H, width) in enumerate(
        [(8, 0.171, 0.035, 0.057), (8, 0.138, 0.076, 0.056), (6, 0.098, 0.102, 0.049)]
    ):
        for k in range(count):
            a = tau * k / count + layer * 0.41 + rand(-0.11, 0.11)
            d = V((cos(a), sin(a), 0))
            w = V((-sin(a), cos(a), 0))
            length = L * rand(0.87, 1.09)
            rise = H * (1 + 0.36 * min(0, sin(a))) + rand(-0.014, 0.014)
            curl = rand(-0.012, 0.014)
            for j in range(49):
                t = j / 48
                for l in range(65):
                    u = l / 32 - 1
                    span = sin(pi * t) ** 0.53
                    h = (
                        rise * (0.42 * t + 0.58 * t**2)
                        + 0.023 * sin(pi * t)
                        + (0.014 * u * u + curl * u) * span
                        + 0.003 * t**8
                    )
                    rad = 0.013 + length * t - 0.013 * u * u * span
                    pos = (
                        d * rad
                        + w * (width * u * span * (0.81 + 0.33 * t) + curl * t * t)
                        + V((0, 0, h))
                    )
                    v.append(world(pos))
                    c = min(
                        1,
                        0.07
                        + 0.35 * t
                        + 0.59 * t**8
                        + 0.23 * abs(u) ** 6
                        + 0.065 * sin(47 * u + 2 * t)
                        + 0.03 * sin(93 * u + t),
                    )
                    tint = (
                        np.array(rgb("fff4e7")) * (1 - c) + np.array(rgb("e82765")) * c
                    )
                    tint[:3] *= 1 + 0.027 * sin(71 * u + 2 * t) + rand(-0.014, 0.014)
                    colors.append(tint)
                    if j and l:
                        i = len(v) - 1
                        faces.append((i - 66, i - 65, i, i - 1))
    petal = link_obj(mesh("荷瓣", v, faces, [m], colors=colors, smooth=True), "花冠")
    mat("蜜黄", "f5ac21", 0.44)
    mat("乳黄", "fff0ba", 0.39)
    mat("金心", "ffcc34", 0.38)
    b = Mesh()
    mat("莲茎", "617436", 0.62, 0)
    b.cord(
        "莲茎",
        [(0, 0, 0), (0.05, -0.01, 0.57), (0.11, 0.01, 0.9), top],
        [0.005, 0.0054, 0.0058, 0.007],
        16,
    )

    def cord(key, pts, r, n=9):
        b.cord(key, [world(p) for p in pts], r, n)

    cord(
        "金心",
        [(0, 0, h) for h in [0, 0.024, 0.045, 0.051, 0.054, 0.056, 0.057, 0.058]],
        [0.009, 0.014, 0.024, 0.029, 0.029, 0.027, 0.018, 0.0001],
        80,
    )
    for j in range(26):
        a = j * 2.4
        r = 0.025 * sqrt(j / 26)
        p = V((r * cos(a), r * sin(a), 0.058 - 0.002 * r / 0.025))
        cord(
            "蜜黄",
            [p + V((0, 0, h)) for h in [-0.001, 0.0005, 0.0014, 0.0017]],
            [0.0017, 0.0019, 0.0012, 0.0001],
            14,
        )
    for j in range(226):
        a = j * 2.4
        d = V((cos(a), sin(a), 0))
        z = V((0, 0, 1))
        r = rand(0.031, 0.05)
        h = 0.06 - (r - 0.03) * 0.82 + rand(-0.006, 0.006)
        p = d * r + z * h
        axis = (z - d * rand(0.2, 1.6)).normalized()
        cord(
            "蜜黄",
            [d * 0.013, d * (r * 0.8) + z * h * 0.52, p + d * 0.001 - z * 0.005, p],
            [0.00082, 0.00078, 0.00062, 0.00055],
        )
        cord(
            "乳黄",
            [p + axis * t for t in [-0.0005, 0.0004, 0.0032, 0.004]],
            [0.0004, 0.00115, 0.00105, 0.00025],
        )
    heart = b.finish("花丝与花药")

    for obj in [petal, heart]:
        obj.location = at
        obj["root_lock"] = 0.0
        z = wind.coords(obj.data)[:, 2]
        f = np.clip(z / 0.98, 0, 1) ** 2
        delta = np.column_stack((0.006 * f, 0.002 * f, 0.0008 * f))
        wind.deform(obj, [("徐风", delta), ("回风", delta * 0.34)], times)
    return petal, heart
