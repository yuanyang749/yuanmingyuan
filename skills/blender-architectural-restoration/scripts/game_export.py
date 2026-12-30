# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Inspect a rigid mesh hierarchy. Optionally export one self-contained GLB."""
import argparse
import json
import math
from pathlib import Path
import shutil
import struct
import sys
import tempfile

import bpy


def inspect(root):
    scene = bpy.context.scene
    if root.parent or not math.isclose(scene.unit_settings.scale_length, 1.0):
        raise ValueError("Use a top-level root and metre scale (1 Blender unit = 1 m)")
    objects = [root, *root.children_recursive]
    graph = bpy.context.evaluated_depsgraph_get()
    stats, warnings = [], set()
    for ob in objects:
        if ob.name not in bpy.context.view_layer.objects or not ob.visible_get():
            raise ValueError(f"{ob.name}: include the entire tree in the active view layer")
        if ob.type not in {'MESH', 'EMPTY'} or ob.instance_type != 'NONE' or (ob.type == 'EMPTY' and ob.data):
            raise ValueError(f"{ob.name}: only rigid meshes and plain empty nodes are supported")
        if ob.animation_data or ob.constraints or (ob.type == 'MESH' and (ob.data.animation_data or ob.data.shape_keys)):
            raise ValueError(f"{ob.name}: animated or constrained object, use an animation export workflow")
        basis = ob.matrix_local.to_3x3()
        if not all(math.isfinite(x) for row in ob.matrix_local for x in row) or (
            min(ob.scale) <= 0 or basis.determinant() <= 0 or not basis.is_orthogonal_axis_vectors
        ):
            raise ValueError(f"{ob.name}: inspect non-finite, mirrored, collapsed or sheared transforms")
        if ob.type == 'EMPTY':
            continue
        evaluated = ob.evaluated_get(graph)
        mesh = evaluated.data
        triangles = len(mesh.loop_triangles)
        if not triangles:
            raise ValueError(f"{ob.name}: no triangles after modifiers")
        stats.append(dict(name=ob.name, triangles=triangles, uv_layers=len(mesh.uv_layers)))
        # An empty OBJECT override can fall back to the mesh on the evaluated copy.
        overrides = {i: slot.material for i, slot in enumerate(ob.material_slots) if slot.link == 'OBJECT'}
        materials = [overrides.get(i, slot.material) for i, slot in enumerate(evaluated.material_slots)]
        if not materials or any(m is None for m in materials):
            warnings.add(f"{ob.name}: missing material")
        for mat in materials:
            if not mat or not mat.node_tree:
                continue
            for node in mat.node_tree.nodes:
                if node.type == 'TEX_IMAGE':
                    if not mesh.uv_layers:
                        warnings.add(f"{ob.name}: image texture without UVs")
                    image = node.image
                    if not image or (not image.packed_file and image.source == 'FILE' and not Path(
                        bpy.path.abspath(image.filepath, library=image.library)
                    ).is_file()):
                        warnings.add(f"{mat.name}: check missing texture")
                elif (node.type.startswith('TEX_') and node.type != 'TEX_COORD') or node.type in {
                    'GROUP', 'BUMP', 'MIX_SHADER', 'VALTORGB'
                }:
                    warnings.add(f"{mat.name}: check or bake {node.type} before using in game")
    if not stats:
        raise ValueError("No mesh under this root")
    return objects, dict(root=root.name, meshes=stats, triangles=sum(m["triangles"] for m in stats),
                         warnings=sorted(warnings))


def verify(path, objects):
    # Check the actual GLB, including empty sockets, before publishing the file.
    with path.open("rb") as src:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", src.read(20))
        if (magic, version, size, kind) != (b'glTF', 2, path.stat().st_size, b'JSON'):
            raise ValueError("Invalid GLB header")
        doc = json.loads(src.read(length))
    if any("uri" in item for k in ("images", "buffers") for item in doc.get(k, [])):
        raise ValueError("Unexpected external resource")
    nodes = doc['nodes']
    links = {nodes[j]['name']: n['name'] for n in nodes for j in n.get('children', [])}
    expected = {o.name: o.parent.name if o.parent else None for o in objects}
    if len(nodes) != len(expected) or {n['name']: links.get(n['name']) for n in nodes} != expected:
        raise ValueError("GLB hierarchy changed, check missing or renamed nodes")
    if {n['name'] for n in nodes if 'mesh' in n} != {o.name for o in objects if o.type == 'MESH'}:
        raise ValueError("GLB mesh nodes changed")
    primitives = [p for n in nodes if 'mesh' in n for p in doc['meshes'][n['mesh']]['primitives']]
    return dict(bytes=size, nodes=len(nodes), primitives=len(primitives),
                materials=len(doc.get("materials", [])), images=len(doc.get("images", [])),
                triangles=sum(doc['accessors'][p['indices']]['count'] // 3 for p in primitives))


def export(objects, dst):
    if dst.suffix.lower() != ".glb" or dst.exists():
        raise ValueError("Choose a new .glb path")
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
    if set(bpy.context.selected_objects) != set(objects):
        raise ValueError("Check object and collection selection locks")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "asset.glb"
        result = bpy.ops.export_scene.gltf(
            filepath=str(path), export_format='GLB', use_selection=True, use_active_scene=True,
            export_yup=True, export_apply=True, export_animations=False, export_extras=False,
            export_cameras=False, export_lights=False,
        )
        if 'FINISHED' not in result:
            raise RuntimeError("GLB export failed")
        stats = verify(path, objects)
        with path.open("rb") as src, dst.open("xb") as dest:
            shutil.copyfileobj(src, dest)
        return stats


def main():
    if not bpy.app.background or not bpy.data.filepath:
        raise ValueError("Run in a separate background Blender with a saved .blend")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="Top-level name of one asset tree")
    parser.add_argument("--out", type=Path, help="New GLB path. Omit for inspection only.")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    root = bpy.context.scene.objects.get(args.root)
    if root is None:
        parser.error(f"No root named {args.root}")
    objects, report = inspect(root)
    if args.out:
        report['glb'] = export(objects, args.out)
    print("GAME_ASSET", json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
