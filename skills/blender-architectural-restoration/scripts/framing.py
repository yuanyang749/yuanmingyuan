# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit one newly generated perspective camera to rigid objects before keyframing."""

from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import bpy


def fit(scene, cam, objects, margin=0.08):
    if (
        not 0 <= margin < 0.5
        or cam.data.type != "PERSP"
        or cam.data.animation_data
        or cam.data.shift_x
        or cam.data.shift_y
    ):
        raise ValueError("Use an unanimated, centered perspective lens")
    bpy.context.view_layer.update()
    points = [
        world_to_camera_view(scene, cam, o.matrix_world @ Vector(p))
        for o in objects
        for p in o.bound_box
    ]
    if any(not cam.data.clip_start < p.z < cam.data.clip_end for p in points):
        raise ValueError("Check camera clipping before fitting")
    extent = max(max(abs(p.x - 0.5), abs(p.y - 0.5)) for p in points)
    old = cam.data.lens
    if extent > 0.5 - margin:
        cam.data.lens = old * (0.5 - margin) / extent
    print("ARCH_FIT", cam.name, old, cam.data.lens)
    return cam.data.lens
