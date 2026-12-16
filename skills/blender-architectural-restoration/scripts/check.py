"""Read-only Blender scene audit. Optional object properties are described in quality.md."""

import bpy
import json
import math
import numpy as np
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

D = bpy.data


def check_roots(obj):
    keys = obj.data.shape_keys
    if not keys:
        return

    def coords(key):
        arr = np.empty(len(key.data) * 3, dtype=np.float32)
        key.data.foreach_get("co", arr)
        return arr.reshape(-1, 3)

    base = coords(keys.reference_key)
    mask = base[:, 2] <= obj["root_lock"]
    for key in keys.key_blocks:
        if key != keys.reference_key and np.any(
            np.abs(coords(key)[mask] - base[mask]) > 1e-5
        ):
            raise ValueError(f"Moving root: {obj.name} / {key.name}")


def inspect(s, cam, obj, graph):
    if obj.get("support"):
        surface = s.objects[obj["support"]].evaluated_get(graph)
        local = surface.matrix_world.inverted()
        origin = obj.matrix_world.translation
        top = origin + Vector((0, 0, 1))
        hit, pt, _, _ = surface.ray_cast(
            local @ top, local.to_3x3() @ Vector((0, 0, -1))
        )
        if not hit:
            yield "no support hit"
        else:
            gap = origin.z - (surface.matrix_world @ pt).z
            if abs(gap) > obj.get("tolerance", 0.015):
                yield f"support gap {gap:.4f} m"
    if obj.get("plaque"):
        for p in obj.bound_box:
            x, y, z = world_to_camera_view(s, cam, obj.matrix_world @ Vector(p))
            if not (
                0.05 <= x <= 0.95
                and 0.05 <= y <= 0.95
                and cam.data.clip_start <= z <= cam.data.clip_end
            ):
                yield "plaque outside safe frame"
                break
    if cam.get("subject") == obj.name and cam.data.type == "PERSP":
        eye = cam.matrix_world.translation
        vec = obj.matrix_world.translation - eye
        hit, _, _, _, block, _ = s.ray_cast(
            graph, eye, vec.normalized(), distance=vec.length
        )
        if hit and block.original != obj.original:
            yield "possible occlusion by " + block.name


def audit(s):
    bpy.context.window.scene = s
    start, end = s.frame_start, s.frame_end
    assert end >= start
    starts = sorted(
        {
            start,
            *[
                m.frame
                for m in s.timeline_markers
                if m.camera and start <= m.frame <= end
            ],
        }
    )
    targets = [o for o in s.objects if o.get("support") or o.get("plaque")]
    for o in s.objects:
        if o.type == "MESH" and "root_lock" in o:
            check_roots(o)
    states = []
    warnings = []
    for a, b in zip(starts, starts[1:] + [end + 1]):
        for frame in sorted({a, (a + b - 1) // 2, b - 1}):
            s.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            assert s.camera and s.camera.name in s.objects, (s.name, frame)
            cam = s.camera.evaluated_get(graph)
            eye = cam.matrix_world.translation
            assert all(math.isfinite(v) for v in eye) and cam.data.lens > 0
            states.append(
                [frame, list(eye), cam.data.lens, cam.data.dof.focus_distance, cam.name]
            )
            selected = list(targets)
            if cam.get("subject"):
                subject = s.objects[cam["subject"]]
                if subject not in selected:
                    selected.append(subject)
            for o in selected:
                obj = o.evaluated_get(graph)
                if not obj.hide_render:
                    warnings.extend(
                        [frame, o.name, msg] for msg in inspect(s, cam, obj, graph)
                    )
    print(
        "ARCH_CHECK",
        json.dumps(
            dict(
                scene=s.name,
                objects=len(s.objects),
                faces=sum(len(m.polygons) for m in D.meshes),
                lights=len(D.lights),
                materials=len(D.materials),
                animation=len(D.actions),
                camera=states,
                warnings=warnings,
                fps=s.render.fps / s.render.fps_base,
            ),
            ensure_ascii=False,
        ),
    )


assert D.filepath, "Open a blend file before this script"
missing = [
    p
    for p in bpy.utils.blend_paths(absolute=True, packed=False)
    if p and not Path(p).exists()
]
if missing:
    raise FileNotFoundError(missing)
for scene in D.scenes:
    audit(scene)
