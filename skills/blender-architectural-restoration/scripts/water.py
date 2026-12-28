# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
from studio import mat, link_obj, mesh
import lookdev


def pond(first, last, span=5, depth=1.12, wakes=()):
    m = mat("湖面", "20463c", 0.2, 0, reuse=False)
    lookdev.water(first, last, material=m)
    g = m.node_tree
    bs = next(n for n in g.nodes if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in g.nodes if n.type == "OUTPUT_MATERIAL")
    wake_normals(g, bs, wakes)
    glass = g.nodes.new("ShaderNodeBsdfGlass")
    glass.location = (178, -486)
    glass.inputs["IOR"].default_value = 1.333
    glass.inputs["Roughness"].default_value = 0.023
    glass.inputs["Color"].default_value = (0.86, 0.974, 0.93, 1)
    g.links.new(bs.inputs["Normal"].links[0].from_socket, glass.inputs["Normal"])
    mix = g.nodes.new("ShaderNodeMixShader")
    mix.location = (516, 105)
    mix.inputs[0].default_value = 0.78
    g.links.new(bs.outputs[0], mix.inputs[1])
    g.links.new(glass.outputs[0], mix.inputs[2])
    ray = g.nodes.new("ShaderNodeLightPath")
    ray.location = (481, -205)
    shadow = g.nodes.new("ShaderNodeMixShader")
    shadow.location = (780, 105)
    clear = g.nodes.new("ShaderNodeBsdfTransparent")
    clear.location = (500, -686)
    g.links.new(ray.outputs["Is Shadow Ray"], shadow.inputs[0])
    g.links.new(mix.outputs[0], shadow.inputs[1])
    g.links.new(clear.outputs[0], shadow.inputs[2])
    out.location = (1000, 105)
    g.links.new(shadow.outputs[0], out.inputs[0])
    bed = mat("池底", "20463c", 0.76, 2, 0.022)

    def plane(name, z, material):
        corners = [
            (i * span, j * span, z) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]
        return link_obj(mesh(name, corners, [(0, 1, 2, 3)], [material]), name)

    return plane("水面", 0, m), plane("池底", -depth, bed)


def wake_normals(g, bs, wakes):
    # Concentric pulses stay at the surfacing point as the fish swims on.
    from lookdev import node

    link = g.links.new
    normal = bs.inputs["Normal"].links[0].from_socket
    coord = node(g, "NewGeometry", -1590, -1050).outputs["Position"]
    for j, (pos, start) in enumerate(wakes):
        y = -1090 - j * 438
        radius = node(g, "VectorMath", -1240, y, "出水点")
        radius.operation = "DISTANCE"
        link(coord, radius.inputs[0])
        radius.inputs[1].default_value = (*pos, 0)
        wave = node(g, "Math", -1000, y)
        wave.operation = "SUBTRACT"
        link(radius.outputs["Value"], wave.inputs[0])
        ripple = node(g, "ValToRGB", -810, y, "扩散波前")
        link(wave.outputs[0], ripple.inputs[0])
        ramp = ripple.color_ramp
        ramp.interpolation = "EASE"
        for p, c in [
            (0.02, 0.31),
            (0.055, 0.04),
            (0.105, 0.52),
            (0.144, 0),
            (0.195, 0.93),
            (0.245, 0),
        ]:
            ramp.elements.new(p).color = (c, c, c, 1)
        ramp.elements[-1].color = (0, 0, 0, 1)
        bump = node(g, "Bump", -490 + j * 205, y)
        link(ripple.outputs[0], bump.inputs["Height"])
        link(normal, bump.inputs["Normal"])
        bump.inputs["Distance"].default_value = 0.006
        for dt, r, strength in [
            (0, -0.21, 0),
            (4, -0.09, 0.84),
            (18, 0.25, 0.47),
            (37, 0.73, 0),
        ]:
            for inp, val in [(wave.inputs[1], r), (bump.inputs["Strength"], strength)]:
                inp.default_value = val
                inp.keyframe_insert("default_value", frame=start + dt)
        normal = bump.outputs[0]
    link(normal, bs.inputs["Normal"])
