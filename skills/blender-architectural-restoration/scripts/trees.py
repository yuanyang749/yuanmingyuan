# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
import random, wind, numpy as np
from math import sin, cos, tau
from studio import D, V, mesh, mat, link_obj, rgb
from joinery import create_finish


def make(at, times, willow=False, seed=8600, scale=1.0, side=-1):

    bark = create_finish(
        "老干 · 裂纹与灰皮",
        ("1e1712", "493e32", "908473"),
        (24, 29, 3.3),
        (0.59, 0.94),
        bump=0.009,
    )

    def fissures():
        n = bark.nodes
        link = bark.links.new
        coord = next(x for x in n if x.type == "TEX_COORD")
        stretch = n.new("ShaderNodeVectorMath")
        stretch.operation = "MULTIPLY"
        stretch.inputs[1].default_value = (39, 41, 5)
        link(coord.outputs["Object"], stretch.inputs[0])
        cells = n.new("ShaderNodeTexVoronoi")
        cells.feature = "DISTANCE_TO_EDGE"
        cells.inputs["Scale"].default_value = 1
        link(stretch.outputs[0], cells.inputs[0])
        ramp = n.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[1].position = 0.135
        link(cells.outputs[0], ramp.inputs[0])
        bs = next(x for x in n if x.type == "BSDF_PRINCIPLED")
        b = n.new("ShaderNodeBump")
        b.inputs["Distance"].default_value = 0.004
        b.inputs["Strength"].default_value = 0.56
        link(ramp.outputs[0], b.inputs["Height"])
        link(bs.inputs["Normal"].links[0].from_socket, b.inputs["Normal"])
        link(b.outputs[0], bs.inputs["Normal"])
        mix = n.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 0.46
        link(bs.inputs["Base Color"].links[0].from_socket, mix.inputs[1])
        link(ramp.outputs[0], mix.inputs[2])
        link(mix.outputs[0], bs.inputs["Base Color"])
        for k, node in enumerate([stretch, cells, ramp, b, mix]):
            node.location = (-1120 + 230 * k, -840)

    fissures()
    bark_material = next(m for m in D.materials if m.node_tree == bark)
    twig = mat("嫩枝", "59492e", 0.71, 0)
    leafmat = mat("树叶 · 透射", "ffffff", 0.56, 0, vertex=True, foliage=True)
    z = V((0, 0, 1))
    result = []
    rng = random.Random(seed)
    r = rng.uniform

    verts = []
    faces = []
    mi = []
    lv = []
    lf = []
    lc = []

    def unit(a):
        return V((cos(a), sin(a), 0))

    def rod(path, radii, N):
        start = len(verts)
        u = None
        phase = r(0, tau)
        for j, p in enumerate(path):
            d = (path[min(j + 1, len(path) - 1)] - path[max(0, j - 1)]).normalized()
            u = (
                d.orthogonal().normalized()
                if u is None
                else (u - u.dot(d) * d).normalized()
            )
            v = d.cross(u)
            for k in range(N):
                a = tau * k / N
                radius = (
                    radii[j]
                    * (0.85 if N > 12 else 1)
                    * (
                        1
                        + 0.077 * sin(5 * a + phase + 0.46 * j)
                        + 0.042 * sin(11 * a - 0.24 * j)
                    )
                )
                verts.append(p + radius * (u * cos(a) + v * sin(a)))
                if j:
                    i = start + j * N + k
                    ii = start + j * N + (k + 1) % N
                    faces.append((i - N, ii - N, ii, i))
                    mi.append(int(N < 7))

    def branch(a, b, width, end, N):
        vec = b - a
        t = vec.orthogonal().normalized()
        h = vec.normalized().cross(t)
        shift = t * r(-0.14, 0.14) + h * r(-0.136, 0.136)
        path = (
            [a]
            + [
                a
                + vec * q
                + (shift * sin(q * 3.14) + t * r(-0.038, 0.038) + h * r(-0.045, 0.045))
                * vec.length
                for q in (0.21, 0.47, 0.73)
            ]
            + [b]
        )
        rod(
            path,
            [
                width,
                width * 0.91,
                0.53 * width + 0.47 * end,
                0.26 * width + 0.74 * end,
                end,
            ],
            N,
        )
        return path

    def blade(p, d, L, color):
        u = d.cross(z).normalized()
        w = (0.084 if willow else 0.245) * L * u
        w = w * cos(L * 83) + d.cross(w) * sin(L * 83)
        m = p + d * (0.452 * L) + z * L * 0.132
        e = p + d * L
        if not willow:
            k = len(lv)
            lv.append(p)
            for t in (0.24, 0.51, 0.77):
                center = p + d * L * t + z * (0.124 * L * sin(t * 3.14))
                span = w * sin(t * 3.14) ** 0.7
                lv.extend([center - span, center + z * 0.042 * L, center + span])
            lv.append(e)
            lf.extend(
                [
                    tuple(k + i for i in f)
                    for f in [
                        (0, 1, 2),
                        (0, 2, 3),
                        (1, 4, 5, 2),
                        (2, 5, 6, 3),
                        (4, 7, 8, 5),
                        (5, 8, 9, 6),
                        (7, 10, 8),
                        (8, 10, 9),
                    ]
                ]
            )
            lc.extend(
                [
                    tuple(g * c for c in color[:3]) + (1,)
                    for g in (
                        0.54,
                        0.7,
                        0.92,
                        0.76,
                        0.95,
                        1.21,
                        0.93,
                        1.06,
                        1.22,
                        1,
                        1.18,
                    )
                ]
            )
            return
        k = len(lv)
        lv.extend([p, m - w, m + z * 0.053 * L, m + w, e])
        lf.extend(
            [
                (k, k + 1, k + 2),
                (k, k + 2, k + 3),
                (k + 2, k + 1, k + 4),
                (k + 3, k + 2, k + 4),
            ]
        )
        lc.extend(
            [
                tuple(g * c for c in color[:3]) + (1,)
                for g in (0.52, 0.94, 1.18, 0.86, 1.12)
            ]
        )

    base = V((0, 0, 0))
    trunk = [
        base + V((side * x, y, h))
        for x, y, h in [
            (0, 0, -0.15),
            (0, 0, 0.11),
            (0.07, -0.02, 0.48),
            (0.24, 0.017, 1.17),
            (0.19, 0.071, 1.71),
            (-0.05, 0.18, 2.35),
            (-0.09, 0.19, 2.88),
            (0.09, 0.14, 3.52),
            (0.31, 0, 3.93),
        ]
    ]
    rod(trunk, [0.56, 0.49, 0.36, 0.315, 0.316, 0.313, 0.287, 0.24, 0.204], 32)
    for j in range(8):
        d = unit(j * 0.785)
        rod(
            [trunk[2], 0.32 * d + z * 0.18, 0.53 * d + z * 0.033, 0.83 * d - z * 0.055],
            [0.172, 0.155, 0.081, 0.012],
            12,
        )
    for j in range(10):
        a = j * 2.4 + side * 0.74
        d = unit(a)
        p = trunk[min(8, 5 + j // 2)]
        q = (
            p
            + d * (r(1.54, 2.45) if j < 6 else r(0.48, 1.33))
            + z * (r(1.4, 2.62) if j < 6 else r(3, 4.1))
        )
        limb = branch(p, q, 0.182 if j < 4 else 0.129, 0.06, 17)
        for k in range(6):
            f = unit(a + r(-1.34, 1.34))
            b = limb[2 + k % 3]
            end = b + f * r(0.83, 1.77) + z * r(0.49, 1.79)
            sub = branch(b, end, 0.062, 0.019, 10)
            for t in range(7):
                start = sub[2 + t % 3]
                aa = a + r(-2.4, 2.4)
                g = unit(aa)
                tip = start + g * r(0.44, 1.13) + z * r(0.22, 1.07)
                shoot = branch(start, tip, 0.021, 0.005, 6)
                for n in range(4):
                    origin = shoot[2 + n % 3]
                    ang = aa + n * 2.4
                    color = rgb(
                        rng.choice(
                            ("7b913c", "69833b", "93a655", "61792f")
                            if willow
                            else ("536e31", "68803c", "45622c", "7b8f40", "3d5b30")
                        )
                    )
                    if willow:
                        length = min(origin.z - 1.23, r(0.65, 4.12))
                        path = [
                            origin
                            + unit(ang) * (0.43 * (1 - (1 - u) ** 5))
                            + z * (0.15 * sin(u * 5) - length * u**1.42)
                            + V((0.11 * sin(6 * u + aa) * u, 0.08 * u, 0))
                            for u in np.linspace(0, 1, 11)
                        ]
                        rod(path, [0.0054 - 0.0046 * j / 10 for j in range(11)], 3)
                        for l in range(27):
                            v = l * 10 / 27
                            pp = path[int(v)].lerp(path[int(v) + 1], v % 1)
                            blade(
                                pp,
                                (
                                    unit(ang + l * 2.4) * 0.55 - z * r(0.35, 1.34)
                                ).normalized(),
                                r(0.13, 0.245),
                                color,
                            )
                    else:
                        b = origin + unit(ang) * r(0.21, 0.54) + z * r(-0.18, 0.48)
                        rod([origin, b], [0.005, 0.0018], 4)
                        for l in range(5):
                            root = origin.lerp(b, 0.2 + l * 0.2)
                            a2 = ang + 2.4 * l
                            end2 = root + unit(a2) * r(0.09, 0.27) + z * r(0.018, 0.18)
                            rod([root, end2], [0.0023, 0.0008], 3)
                            for h in range(6):
                                blade(
                                    root.lerp(end2, (h + 1) / 6),
                                    (
                                        unit(a2 + 2.4 * h) + z * r(-0.7, 0.87)
                                    ).normalized(),
                                    r(0.086, 0.167),
                                    color,
                                )
    name = ("垂柳" if willow else "阔叶") + (" · 西" if side < 0 else " · 东")
    for m in [
        mesh(name + "枝", verts, faces, [bark_material, twig], mi, smooth=True),
        mesh(name + "叶", lv, lf, [leafmat], colors=lc, smooth=True),
    ]:
        o = link_obj(m, m.name, at)
        o.scale = (scale,) * 3
        result.append(o)
        o["root_lock"] = 0.42
        x, y, h = wind.coords(m).T
        amp = np.clip((h - 0.42) / 9, 0, 2) ** 1.8 * (0.093 if willow else 0.065)
        phase = 0.52 * x + 0.46 * y + 0.22 * h + seed

        def offset(q):
            return np.column_stack(
                (amp * np.cos(q), amp * 0.36 * np.sin(q), amp * 0.13 * np.sin(q))
            )

        wind.deform(
            o, [("主风", offset(phase)), ("回风", offset(phase + 1.571))], times
        )
    return result
