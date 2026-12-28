# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
from math import pi, tau, cos, sin, atan2
import math
from mathutils import Vector
import numpy as np
from studio import mesh, mat, link_obj, rgb
from wind import deform

rings = [
    [0, 0.008, 0.006, 0.016],
    [0.025, 0.043, 0.039, 0.041],
    [0.068, 0.062, 0.065, 0.063],
    [0.128, 0.078, 0.089, 0.084],
    [0.192, 0.087, 0.109, 0.098],
    [0.275, 0.091, 0.117, 0.108],
    [0.355, 0.088, 0.111, 0.105],
    [0.435, 0.078, 0.098, 0.089],
    [0.533, 0.057, 0.073, 0.061],
    [0.624, 0.032, 0.044, 0.037],
    [0.69, 0.019, 0.029, 0.026],
    [0.744, 0.013, 0.026, 0.025],
    [0.766, 0.003, 0.004, 0.003],
]


def school(first, last, paths, surface_z=0):
    if first >= last:
        raise ValueError("Expected at least two frames")
    eye = mat("鱼眼", "140e0a", 0.17, 0, reuse=False)
    shell = mat("珠鳞", "ffffff", 0.32, 0, vertex=True, reuse=False)
    shell_bs = next(n for n in shell.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shell_bs.inputs["Coat Weight"].default_value = 0.37
    shell_bs.inputs["Metallic"].default_value = 0.13
    shell.node_tree.links.new(
        shell_bs.inputs[0].links[0].from_socket, shell_bs.inputs["Emission Color"]
    )
    shell_bs.inputs["Emission Strength"].default_value = 0.15
    fin = mat("尾鳍", "ffffff", 0.42, 0, vertex=True, foliage=True)
    result = []
    for j, (size, depth, hexcode, white, *p) in enumerate(paths):
        pts = [Vector((x, y)) for x, y in zip(p[::2], p[1::2])]
        vs = []
        fs = []
        colors = []
        mi = []
        paint = np.array(rgb(f"{hexcode:06x}"))

        def grid(rows, cols, slot, fn):
            for a in range(rows + 1):
                for b in range(cols + 1):
                    u, v = a / rows, b / cols
                    x, y, z = fn(u, v, a)
                    k = len(vs)
                    gain = 1
                    if slot == 0 and 0.135 < x < 0.684:
                        row = v * 31
                        col = x * 42 + 0.24 * cos(row * pi) + 0.27 * cos(2 * row * pi)
                        f = col % 1
                        fade = min(1, (x - 0.135) * 22, (0.684 - x) * 19)
                        relief = fade * (0.00165 * f**2 - 0.0007 * cos(row * tau))
                        y += relief * cos(v * tau)
                        z += relief * sin(v * tau)
                        gain = 1 + fade * (
                            0.23 * cos(f * tau)
                            - 0.18 * cos(row * tau)
                            + 0.07 * cos(col * 7 + row * 5)
                        )
                    vs.append((0.36 - x, y, z))
                    spot = (
                        sin(23 * x + j + 4 * y)
                        + 0.63 * sin(34 * y - 11 * x + j)
                        + 0.31 * cos(z * 54)
                        + 0.12 * cos(117 * x + 47 * y)
                        + 0.16 * sin(168 * y + 73 * x)
                        + 0.19 * cos(96 * x - 16 * y)
                    )
                    c = (
                        np.array(rgb("ffe8cb"))
                        if spot > 1.76 - 2.37 * white or z < -0.071
                        else paint.copy()
                    )
                    c[:3] *= (
                        gain * (0.86 + 0.12 * cos(34 * y))
                        if not slot
                        else 0.78 + 0.21 * cos(88 * v) + 0.16 * u
                    )
                    if (
                        slot == 2
                        and abs(cos(pi * u)) < 0.82
                        and abs(sin(tau * v)) < 0.88
                        and cos(tau * v) > 0
                    ):
                        c = np.array(
                            rgb(
                                "e0ac50"
                                if abs(cos(pi * u)) > 0.51 or abs(sin(tau * v)) > 0.59
                                else "151116"
                            )
                        )
                    if slot == 1:
                        c[:3] = (
                            c[:3] * (1 - 0.55 * u)
                            + np.array([0.82, 0.63, 0.46]) * 0.55 * u
                        )
                    colors.append(c)
                    if a and b:
                        fs.append((k - cols - 2, k - 1, k, k - cols - 1))
                        mi.append(slot)

        def body(u, v, k):
            q = u * (len(rings) - 1)
            idx = min(int(q), len(rings) - 2)
            x, r, up, down = [
                a + (b - a) * (q - idx) for a, b in zip(rings[idx], rings[idx + 1])
            ]
            a = tau * v
            return x, r * cos(a), sin(a) * (up if v < 0.5 else down)

        grid(216 if j < 3 else 48, 144 if j < 3 else 64, 0, body)

        def tail(u, v, k):
            h = 2 * v - 1
            return (
                0.692 + u * (0.196 + 0.135 * abs(h) ** 1.4 - 0.031 * h**10),
                0.035 * u * u * cos(pi * h),
                h * (0.021 + 0.131 * u**1.4) + 0.004 * u * sin(v * 88),
            )

        grid(24, 86, 1, tail)
        grid(
            7,
            16,
            1,
            lambda u, v, k: (
                0.225 + 0.38 * v + 0.088 * u,
                0.009 * u * sin(v * pi),
                0.105
                - 0.061 * v * v
                + u * (0.012 + 0.067 * sin(pi * v) ** 0.56) * (1.25 - 0.81 * v),
            ),
        )
        for side in (-1, 1):
            for pair in (0, 1):

                def flipper(u, v, k):
                    s = (
                        u
                        * (0.32 + 0.68 * sin(pi * v) ** 0.55)
                        * (0.97 + 0.03 * cos(v * 88))
                        * (0.71 if pair else 1)
                    )
                    return (
                        0.172 + pair * 0.224 + 0.056 * v + s * (0.063 + 0.128 * v),
                        side * ((0.033 if pair else 0.052) + s * (0.159 - 0.069 * v)),
                        -0.016
                        - 0.024 * pair
                        - s * 0.055 * v
                        + 0.012 * s * cos(v * 6 + j),
                    )

                grid(15, 64, 1, flipper)

            def gill(u, v, k):
                z = 0.075 * (v - 0.37)
                x = 0.159 + 0.019 * sin(v * pi) + 0.0025 * u
                return (
                    x,
                    side
                    * (
                        0.0855 * math.sqrt(max(0.01, 1 - (z / 0.103) ** 2))
                        + 0.0015 * sin(pi * u)
                    ),
                    z,
                )

            grid(3, 31, 2, gill)
            grid(
                4,
                22,
                1,
                lambda u, v, k: (
                    0.016 - 0.059 * v + 0.015 * v * v,
                    side * (0.021 + 0.032 * v + 0.0018 * u),
                    -0.017 - 0.016 * v * v,
                ),
            )
            grid(
                16,
                28,
                2,
                lambda u, v, k: (
                    0.091 + 0.022 * cos(pi * u),
                    side * (0.066 + 0.019 * sin(pi * u) * cos(tau * v)),
                    0.026 + 0.019 * sin(pi * u) * sin(tau * v),
                ),
            )
        ob = link_obj(
            mesh(
                "游鱼",
                vs,
                fs,
                [shell, fin, eye],
                indices=mi,
                colors=colors,
                smooth=True,
            ),
            "游鱼 · %02d" % (j + 1),
        )
        result.append(ob)
        ob.scale = (size,) * 3
        phase = 2.53 * j
        times = sorted(set([*range(first, last, 3), last]))
        x, y, z = np.asarray(vs).T
        d = np.clip(0.36 - x, 0, 1)

        def bend(a):
            dy = 0.206 * d**2 * np.sin(a - 5.4 * d)
            return np.column_stack((np.zeros_like(d), dy, 0.09 * dy))

        def beat(f):
            t = (f - first) / 24
            b = phase + (8.1 + 1.34 * sin(phase)) * t + 1.16 * sin(1.88 * t + phase)
            drive = 0.68 + 0.23 * cos(1.88 * t + phase)
            return drive * cos(b), drive * sin(b)

        deform(ob, [("摆尾", bend(0)), ("回摆", bend(pi / 2))], times, beat)
        a, b, c, e = pts
        prev = None
        for f in times:
            t = (f - first) / 24
            u = (f - first) / (last - first)
            u += 0.026 * (sin(tau * u + phase) - sin(phase))
            v = 1 - u
            xy = v**3 * a + 3 * v * v * u * b + 3 * v * u * u * c + u**3 * e
            tangent = v * v * (b - a) + 2 * v * u * (c - b) + u * u * (e - c)
            angle = atan2(tangent.y, tangent.x)
            if prev != None:
                angle += round((prev - angle) / tau) * tau
            prev = angle
            ob.location = (*xy, surface_z - depth - 0.035 * cos(t * 1.41 + phase))
            ob.rotation_euler = (
                0.067 * sin(4.5 * t + phase),
                -0.051 * sin(t * 1.41 + phase),
                angle,
            )
            for key in ("location", "rotation_euler"):
                ob.keyframe_insert(key, frame=f)
    return result
