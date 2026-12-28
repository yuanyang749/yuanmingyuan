# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic stills only. Run in an isolated Blender process, never save the input."""

from pathlib import Path
import sys, json, argparse, time, hashlib
import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from timeline import samples, clock

MODES = ("wire", "clay", "material", "light", "environment", "final")


def override(wire):
    m = bpy.data.materials.new("Diagnostic")
    m.use_nodes = True
    g = m.node_tree
    bs = g.nodes.get("Principled BSDF") or next(
        n for n in g.nodes if n.type == "BSDF_PRINCIPLED"
    )
    bs.inputs[0].default_value = (0.54, 0.51, 0.46, 1)
    bs.inputs["Roughness"].default_value = 0.84
    if wire:
        edge = g.nodes.new("ShaderNodeWireframe")
        edge.use_pixel_size = True
        edge.inputs[0].default_value = 0.53
        mix = g.nodes.new("ShaderNodeMixRGB")
        mix.inputs[1].default_value = (0.81, 0.84, 0.77, 1)
        mix.inputs[2].default_value = (0.012, 0.052, 0.055, 1)
        g.links.new(edge.outputs[0], mix.inputs[0])
        g.links.new(mix.outputs[0], bs.inputs[0])
    return m


def clean_png(path):
    # Ignore variable render timestamps and private labels. Keep color profiles.
    data = path.read_bytes()
    pos = 8
    parts = [data[:8]]
    while pos < len(data):
        end = pos + 12 + int.from_bytes(data[pos : pos + 4], "big")
        if data[pos + 4 : pos + 8] not in (b"tEXt", b"iTXt", b"zTXt", b"eXIf", b"tIME"):
            parts.append(data[pos:end])
        pos = end
    path.write_bytes(b"".join(parts))


def measure(path):
    im = bpy.data.images.load(str(path), check_existing=False)
    try:
        data = np.empty(len(im.pixels), dtype=np.float32)
        im.pixels.foreach_get(data)
        rgba = data.reshape(-1, 4)
        rgb = rgba[rgba[:, 3] > 0.1, :3]
        if not len(rgb):
            return dict(issue="透明空帧")
        if not np.isfinite(rgb).all():
            return dict(issue="非有限像素")
        y = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
        lo, hi = np.percentile(y, [1, 99])
        return dict(
            low=round(float(lo), 5),
            high=round(float(hi), 5),
            clipped=round(float((y > 0.99).mean()), 5),
            issue="疑似黑帧"
            if hi < 0.003
            else "疑似纯色帧"
            if hi - lo < 0.001
            else "亮部大面积截断"
            if (y > 0.99).mean() > 0.2
            else "",
        )
    finally:
        bpy.data.images.remove(im)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("out", type=Path)
    cli.add_argument("--frames", default="mid")
    cli.add_argument("--passes", default=",".join(MODES))
    cli.add_argument("--width", type=int, default=640)
    cli.add_argument("--samples", type=int, default=6)
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--minutes", type=float, default=15)
    args = cli.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if not bpy.app.background or not bpy.data.filepath:
        cli.error("Open a saved .blend in background mode")
    s = bpy.context.scene
    modes = list(dict.fromkeys(args.passes.split(",")))
    if (
        not set(modes) <= set(MODES)
        or args.width < 64
        or args.samples < 1
        or not 0 <= args.seed <= 2147483647
        or not 0 < args.minutes < float("inf")
    ):
        cli.error("Invalid settings")
    frames = samples(s, args.frames)
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    r = s.render
    r.engine = "CYCLES"
    r.resolution_y = round(r.resolution_y * args.width / r.resolution_x)
    r.resolution_x = args.width
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    r.use_stamp = False
    r.use_border = False
    r.use_sequencer = False
    r.use_compositing = False
    r.use_persistent_data = True
    s.cycles.samples = args.samples
    s.cycles.use_animated_seed = False
    s.cycles.seed = args.seed
    s.cycles.denoising_use_gpu = False
    orig_world = s.world
    blur = r.use_motion_blur
    neutral = bpy.data.worlds.new("Neutral")
    neutral.use_nodes = True
    bg = next(n for n in neutral.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.66, 0.69, 0.72, 1)
    bg.inputs[1].default_value = 1
    key = bpy.data.objects.new("Studio key", bpy.data.lights.new("Studio key", "SUN"))
    key.data.energy = 2.8
    key.data.angle = 0.25
    key.rotation_euler = (0.72, -0.58, 0)
    s.collection.objects.link(key)
    # Keep real lighting and reflections, replace only the camera background.
    isolated = orig_world.copy() if orig_world else neutral.copy()
    if isolated.use_nodes:
        g = isolated.node_tree
        output = next(
            (n for n in g.nodes if n.type == "OUTPUT_WORLD" and n.is_active_output),
            None,
        )
        if output and output.inputs[0].is_linked:
            mix = g.nodes.new("ShaderNodeMixShader")
            g.links.new(g.nodes.new("ShaderNodeLightPath").outputs[0], mix.inputs[0])
            g.links.new(output.inputs[0].links[0].from_socket, mix.inputs[1])
            fill = g.nodes.new("ShaderNodeBackground")
            fill.inputs[0].default_value = (0.66, 0.69, 0.72, 1)
            g.links.new(fill.outputs[0], mix.inputs[2])
            g.links.new(mix.outputs[0], output.inputs[0])
    layer = bpy.context.view_layer
    if len([v for v in s.view_layers if v.use]) != 1 or not layer.use:
        cli.error("Use one active render layer in a scene copy")
    original = layer.material_override
    overrides = {"wire": override(True), "clay": override(False)}
    report = dict(
        blender=bpy.app.version_string,
        scene=s.name,
        fps=r.fps / r.fps_base,
        seed=args.seed,
        width=r.resolution_x,
        height=r.resolution_y,
        samples=args.samples,
        frames=frames,
        passes=modes,
        complete=False,
        results=[],
    )

    def save():
        temp = out / "report.tmp"
        temp.write_text(json.dumps(report, ensure_ascii=False, indent=2))
        temp.replace(out / "report.json")

    save()
    for f in frames:
        s.frame_set(f)
        cam = s.camera
        if not cam:
            raise ValueError("Missing camera")
        subject = cam.get("study_subject", "")
        dof = cam.data.dof.use_dof
        hidden = {
            o: o.hide_render
            for o in s.objects
            if o.type == "LIGHT" or o.get("study_group")
        }
        for mode in modes:
            if time.monotonic() - started >= args.minutes * 60:
                raise TimeoutError("Budget reached before next still")
            t = time.monotonic()
            flat = mode in ("wire", "clay", "material")
            full = mode in ("environment", "final")
            for obj, hide in hidden.items():
                group = obj.get("study_group")
                obj.hide_render = (
                    hide
                    or (flat and obj.type == "LIGHT")
                    or (not full and bool(group) and group != subject)
                )
            key.hide_render = not flat
            s.world = neutral if flat else orig_world if full else isolated
            layer.material_override = overrides.get(mode, original)
            cam.data.dof.use_dof = dof and mode == "final"
            r.use_motion_blur = blur and mode == "final"
            name = f"{f:06d}-{mode}.png"
            path = out / name
            r.filepath = str(path)
            bpy.context.view_layer.update()
            eye = cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
            row = dict(
                frame=f,
                seconds=clock(s, f),
                mode=mode,
                file=name,
                camera=cam.name,
                matrix=[round(v, 6) for line in eye.matrix_world for v in line],
                lens=eye.data.lens,
                projection=eye.data.type,
                shift=[eye.data.shift_x, eye.data.shift_y],
                sensor=[
                    eye.data.sensor_width,
                    eye.data.sensor_height,
                    eye.data.sensor_fit,
                ],
                exposure=s.view_settings.exposure,
                transform=s.view_settings.view_transform,
                look=s.view_settings.look,
                focus=eye.data.dof.focus_distance,
                subject=subject,
            )
            bpy.ops.render.render(write_still=True)
            clean_png(path)
            row.update(
                elapsed=round(time.monotonic() - t, 3),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                **measure(path),
            )
            report["results"].append(row)
            save()
            print("PASS", name, row["elapsed"], row["issue"], flush=True)
        for obj, hide in hidden.items():
            obj.hide_render = hide
        cam.data.dof.use_dof = dof
        r.use_motion_blur = blur
        s.world = orig_world
        layer.material_override = original
    report["complete"] = True
    save()


if __name__ == "__main__":
    main()
