# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
import random, wind, numpy as np
from math import sin, cos, tau, pi
from studio import D, V, mesh, mat, link_obj, rgb


def make(at, times, seed=2311, shoots=13):
    from joinery import Mesh, create_finish

    r = random.Random(seed).uniform
    create_finish(
        "桃皮", ("301915", "553328", "9b7351"), (22, 19, 6), (0.45, 0.81), bump=0.004
    )
    mat("绯芯", "b51d3b", 0.43)
    mat("花丝", "ffe1bf", 0.52)
    mat("花粉", "ed9e22", 0.45)
    mat("嫩尖", "7a972d", 0.57)
    mat("春瓣", "ffffff", 0.45, 0, vertex=True, foliage=True)
    tree = Mesh()
    vs = []
    faces = []
    cc = []

    def petal(pts, color):
        vs.append(pts)
        cc.append(color)

    def bloom(pt, n, R, rich):
        n.normalize()
        u = n.orthogonal().normalized()
        v = n.cross(u)
        up = n * R
        a0 = r(0, 6.28)
        tree.cord("绯芯", [pt, pt + up * 0.19], [R * 0.115, R * 0.21], 7)
        base = pt + up * 0.16
        for j in range(5):
            a = a0 + j * tau / 5
            d = (u * cos(a) + v * sin(a)) * R * r(0.86, 1.08)
            side = n.cross(d)
            rim = np.array(rgb("ffceda" if r(0, 1) > 0.4 else "ffb6c7"))
            root = np.array(rgb("dc3752"))
            h = r(0.21, 0.57)
            m, k = (24, 24) if rich else (5, 5)
            for i in range(m + 1):
                t = i / m
                for l in range(k + 1):
                    f = 2 * l / k - 1
                    q = (
                        base
                        + d * (t - 0.075 * t**6 * cos(pi * f * 1.2) - 0.32 * t * f * f)
                        + side * 0.61 * f * sin(pi * t * 0.81) ** 0.65
                        + up
                        * (
                            t * h
                            + 0.19 * t * t
                            + 0.144 * f * f * sin(t * pi)
                            + 0.022 * sin(7 * f + j) * t**4
                        )
                    )
                    col = root + (rim - root) * min(1, t**0.47 + 0.058 * cos(33 * f))
                    petal(q, col)
                    if i and l:
                        z = len(vs) - 1
                        faces.append((z - k - 2, z - k - 1, z, z - 1))
        for l in range(35 if rich else 4):
            a = l * 2.4
            d = u * cos(a) + v * sin(a)
            p = base + d * R * r(0.11, 0.34) + up * r(0.46, 0.82)
            tree.cord("花丝", [base, p], [R * 0.016, R * 0.01], 4)
            tree.cord(
                "花粉",
                [p, p + up * 0.026, p + up * 0.059, p + up * 0.076],
                [R * 0.01, R * 0.034, R * 0.032, R * 0.006],
                7,
            )

    def twig(a, b, hero=False):
        axis = b - a
        tree.cord(
            "桃皮",
            [a, a + axis * 0.5 + V((0, 0, 0.0 if hero else 0.006)), b],
            [0.009, 0.006, 0.002],
            8,
        )
        for j in range(6 if hero else 9):
            p = a + axis * ((j + 0.72) / (6 if hero else 9))
            u = j * 2.4
            d = V((cos(u), sin(u), r(0.12, 1.02))).normalized()
            if hero:
                d = V((0.35 * sin(4 * j), -1, 0.36 + 0.21 * cos(j))).normalized()
            if hero:
                anchor = p
                p = p + V((0.004 * sin(j), -0.026, 0.017 * cos(j)))
                tree.cord("桃皮", [anchor, p], [0.0028, 0.0019], 7)
            bloom(p, d, r(0.029, 0.043) if hero else r(0.028, 0.052), hero)
            if j % 3 == 1:
                tip = p + V((0.017, -0.01, 0.033))
                tree.cord("桃皮", [p, tip], [0.0023, 0.0018], 6)
                tree.cord(
                    "绯芯",
                    [tip + V((0, 0, z)) for z in (0, 0.007, 0.016, 0.023)],
                    [0.003, 0.008, 0.007, 0.0006],
                    9,
                )
            if j % 2 and not hero:
                q = p + 0.071 * d + V((0, 0, 0.028))
                m = (p + q) / 2
                t = d.orthogonal().normalized() * 0.014
                tree.add(
                    "嫩尖",
                    [p, m + t, m + V((0, 0, 0.009)), q, m - t],
                    [(0, 1, 2), (1, 3, 2), (2, 3, 4), (0, 2, 4)],
                    True,
                )

    base = V((0, 0, 0))
    tree.cord(
        "桃皮",
        [
            base,
            base + V((0.11, 0, 0.64)),
            base + V((-0.13, 0, 1.12)),
            base + V((-0.12, 0.04, 1.5)),
        ],
        [0.18, 0.16, 0.133, 0.085],
        20,
    )
    for j in range(10):
        a = j * 2.4
        d = V((cos(a), sin(a), r(0.42, 1.28)))
        p = base + V((-0.12, 0, 1.12 + 0.05 * j))
        q = p + d * r(0.81, 1.24)
        elbow = p + d * 0.35 + V((0.083 * sin(a), -0.06, 0.13))
        tree.cord(
            "桃皮",
            [p, elbow, q.lerp(elbow, 0.38) + V((0.08, 0.043, 0)), q],
            [0.071, 0.05, 0.035, 0.02],
            14,
        )
        for k in range(shoots):
            c = a + r(-1, 1)
            u = V((cos(c), sin(c), r(0.13, 1.14)))
            fork = q.lerp(elbow, r(0, 0.64))
            end = fork + u * r(0.37, 1.03)
            mid = fork.lerp(end, 0.47) + V((0.062, -0.059, 0.08))
            tree.cord("桃皮", [fork, mid, end], [0.019, 0.013, 0.006], 9)
            twig(mid, mid + u * 0.26 + V((-0.16, 0.09, 0.19)))
            for z in (-1, 1):
                twig(end, end + u * 0.29 + V((0.16 * z, 0.12 * z, r(0.04, 0.25))))
    p = V((-0.53, -2.18, 2.06))
    q = V((0.01, -2.24, 2.29))
    tree.cord(
        "桃皮", [(-0.12, 0, 1.4), (-0.71, -1.07, 1.69), p], [0.058, 0.029, 0.009], 12
    )
    twig(p, q, True)
    twig(p.lerp(q, 0.63), V((-0.19, -2.11, 2.52)), True)
    o = tree.finish("桃树 · 枝干、花丝与花药")
    f = link_obj(
        mesh("桃瓣", vs, faces, [D.materials["春瓣"]], colors=cc, smooth=True),
        "桃树 · 五瓣花冠",
    )

    for obj in (o, f):
        obj.location = at
        obj["root_lock"] = 0.34
        wind.tree(obj, wind.coords(obj.data), times)
    return o, f
