# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Lacquer case and removable jade disc. Original study, front towards -Y."""
import sys
from math import cos, sin, tau
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from joinery import Mesh, node
from materials import srgb
from studio import look


def anchor(name, parent=None, at=(0, 0, 0)):
    obj = node(None, name, at)
    obj.empty_display_size = 0.015
    obj.parent = parent
    return obj


def finish(mesh, name, parent):
    # Profile dimensions below are in mm. Keep all exported transforms at unit scale.
    mesh.v = [tuple(x * 0.001 for x in p) for p in mesh.v]
    obj = mesh.finish(name, -parent.location)
    obj.parent = parent


def profile(mesh, mat, sections, *, rectangle=False, solid=False, count=96):
    """Stack (height, outer radius) rings. Close with caps or wrap to an inner wall."""
    points = []
    for z, radius in sections:
        if rectangle:
            for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
                for j in range(9):
                    a = tau * (i + j / 8) / 4
                    points.append((sx * (radius - 9) + 9 * cos(a),
                                   sy * (radius - 21) + 9 * sin(a), z))
        else:
            for j in range(count):
                a = tau * j / count
                points.append((radius * cos(a), radius * sin(a), z))
    n = len(points) // len(sections)
    faces = []
    for i in range(len(sections) - int(solid)):
        a, b = i * n, (i + 1) * n % len(points)
        for j in range(n):
            k = (j + 1) % n
            faces.append((a + j, a + k, b + k, b + j))
    if solid:
        faces.extend((tuple(reversed(range(n))), tuple(range(len(points) - n, len(points)))))
    mesh.add(mat, points, faces, smooth=not rectangle and not solid)


def petals(mesh, z, start, tip, count, height):
    """Raised ridges catch glancing light on the inlay."""
    mid = (start + tip) / 2
    for i in range(count):
        a = tau * i / count
        pts = [(start, 0, 0), (mid, -6, 0), (tip, 0, 0), (mid, 6, 0), (mid, 0, height)]
        mesh.add("Gold", [(x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), z+h) for x, y, h in pts],
                 [(k, (k + 1) % 4, 4) for k in range(4)] + [(3, 2, 1, 0)])


def case():
    root = anchor("CaseRoot")
    pivot = anchor("LidPivot", root, (0, 0.133, 0.063))
    rest = anchor("Rest", root, (0, 0, 0.051))
    jade = anchor("Jade", root, rest.location)
    anchor("Grip", jade, (0, -0.081, 0))

    body = Mesh()
    profile(body, "Oxide", [(0, 132), (2, 134), (6, 134), (8, 139)], rectangle=True, solid=True)
    profile(body, "Gold", [(8, 139), (9, 141), (10, 141), (10, 126), (8, 126)], rectangle=True)
    profile(body, "Lacquer", [(10, 141), (11, 142), (15, 142), (18, 140), (52, 140),
                               (55, 142), (60, 142), (61, 141), (61, 128), (59, 126),
                               (12, 126), (10, 128)], rectangle=True)
    profile(body, "Gold", [(61, 141), (62, 142), (62.5, 141), (62.5, 128),
                            (61, 128)], rectangle=True)
    profile(body, "Velvet", [(8, 126), (42, 126), (44, 124)], rectangle=True, solid=True)
    for r in (99, 102):
        profile(body, "Gold", [(44, r+0.6), (44.6, r), (44, r-0.6)], count=80)
    # Rosette on the front lip, fixed to the body below the lid sweep.
    rosette = Mesh()
    profile(rosette, "Gold", [(0, 16), (2, 16), (3, 15), (3, 12), (2.5, 11)],
            solid=True, count=48)
    profile(rosette, "Lacquer", [(2.5, 6), (6, 6), (7, 5)], solid=True, count=32)
    rosette.v = [(x, -128-z, 35+y) for x, y, z in rosette.v]
    finish(rosette, "Knob", root)
    finish(body, "Tray", root)

    lid = Mesh()
    profile(lid, "Lacquer", [(64, 141), (65, 142), (74, 142), (76, 140), (76, 137),
                              (81, 132), (82, 130)], rectangle=True, solid=True)
    profile(lid, "Gold", [(76, 140), (77, 139), (77, 137), (76, 137)], rectangle=True)
    profile(lid, "Gold", [(82, 123), (82.7, 122), (82, 121)], rectangle=True)
    profile(lid, "Velvet", [(63, 124), (64, 125)], rectangle=True, solid=True)
    for r in (51, 54):
        profile(lid, "Gold", [(82, r+0.9), (83, r), (82, r-0.9)])
    petals(lid, 82, 11, 47, 8, 1.4)
    profile(lid, "Gold", [(82, 9), (83, 9), (84, 8)], solid=True, count=32)
    profile(lid, "Jadeite", [(84, 7), (85, 6), (86, 4)], solid=True, count=32)
    profile(lid, "Gold", [(62.4, 116), (63, 117), (63, 115)], rectangle=True)
    profile(lid, "Gold", [(62.6, 111), (63, 111.5), (63, 110.5)], rectangle=True)
    finish(lid, "Cover", pivot)

    # A separate pair of hinge knuckles on each side of the opening seam.
    for parent, name, offset in ((root, "Pins", 0.091), (pivot, "Sleeves", 0.107)):
        barrels = Mesh()
        for side in (-1, 1):
            x = side * offset * 1000
            profile(barrels, "Gold", [(x-7.9, 2.5), (x-7.5, 3), (x+7.5, 3), (x+7.9, 2.5)],
                    solid=True, count=24)
        barrels.v = [(z, 133+y, 63-x) for x, y, z in barrels.v]
        for side in (-1, 1):
            barrels.box("Gold", side * offset * 1000, 131.5, 57.5 if parent == root else 68.5, 13, 3, 7)
        finish(barrels, name, parent)

    disc = Mesh()
    profile(disc, "Jadeite", [(44, 84), (44.4, 86), (46, 87.5), (48, 88),
                                (54, 88), (56, 87.5), (57.6, 86), (58, 84),
                                (58, 26), (57.5, 24), (56, 23), (54, 22.5),
                                (48, 22.5), (46, 23), (44.5, 24), (44, 26)])
    for r in (30, 76, 80):
        profile(disc, "Gold", [(58, r+0.8), (58.6, r+0.3), (58.6, r-0.3), (58, r-0.8)])
    petals(disc, 58, 36, 70, 12, 0.8)
    finish(disc, "Bi", jade)


def main(dst):
    if not bpy.app.background or dst.exists() or dst.suffix != ".blend":
        raise ValueError("Run in background with a new .blend path")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    for name, color, metal, rough in (
        ("Lacquer", "921f14", 0, 0.26), ("Oxide", "421914", 0, 0.38),
        ("Gold", "f6ba58", 0.88, 0.28), ("Velvet", "58121b", 0, 0.81),
        ("Jadeite", "82cfb7", 0, 0.21), ("Slate", "26373d", 0, 0.68),
    ):
        mat = bpy.data.materials.new(name)
        mat.use_backface_culling = True
        if not mat.node_tree:
            mat.use_nodes = True
        bs = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bs.inputs["Base Color"].default_value = mat.diffuse_color = srgb(color)
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
    case()

    # Studio helpers are siblings of the export root.
    floor = Mesh()
    floor.box("Slate", 0, 0, -0.015, 4, 4, 0.03)
    floor.finish("Studio")
    scene.world = bpy.data.worlds.new("Fill")
    scene.world.color = (0.24, 0.28, 0.32)
    for name, pos, power, size in (("Key", (-0.39, -0.4, 0.6), 9, 0.46),
                                    ("Rim", (0.28, 0.42, 0.48), 7, 0.27)):
        light = bpy.data.lights.new(name, "AREA")
        light.energy, light.size = power, size
        look(node(light, name, pos), (0, 0, 0.04))
    cam = node(bpy.data.cameras.new("Lens"), "Preview", (0.38, -0.76, 0.73))
    cam.data.lens = 46
    look(cam, (0, 0, 0.130))
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.render.resolution_x, scene.render.resolution_y = 1280, 960
    scene.render.filepath = "//frames/"
    scene.render.use_stamp_filename = False
    bpy.ops.wm.save_as_mainfile(filepath=str(dst), copy=True, compress=True)


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
