"""Local Blender packer and remote Cycles worker for colab.py. No account data."""

import hashlib
import json
import shutil
import subprocess as sp
import sys
from fractions import Fraction
from pathlib import Path

VERSION = "5.2.1"
ARCHIVE = "https://download.blender.org/release/Blender5.2/blender-5.2.1-linux-x64.tar.xz"
ARCHIVE_SHA = "a31f524fa99a527d3d52b7f5aaa68c34e1a19d5a1c9473f79c5cc610fd5b10e9"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def prepare(folder, first, last, chunk, samples):
    import bpy

    d, s = bpy.data, bpy.context.scene
    r = s.render
    if not bpy.app.background or len(d.scenes) != 1 or not s.camera:
        raise ValueError("Use a single camera-ready scene in background Blender")
    if (
        d.libraries
        or d.sounds
        or d.movieclips
        or (s.sequence_editor and s.sequence_editor.strips)
        or d.cache_files
        or d.volumes
    ):
        raise ValueError(
            "Linked libraries, audio, video, VSE and external caches require a separate scene copy"
        )
    if r.use_border or r.use_multiview or s.frame_step != 1:
        raise ValueError("Use full frame, single view, frame step 1")
    if any(n.type == "OUTPUT_FILE" for tree in d.node_groups for n in tree.nodes):
        raise ValueError("Disable compositor file outputs in a separate copy")
    start = s.frame_start if first is None else first
    end = s.frame_end if last is None else last
    w, h = [int(v * r.resolution_percentage // 100) for v in (r.resolution_x, r.resolution_y)]
    if not s.frame_start <= start <= end <= s.frame_end or w % 2 or h % 2:
        raise ValueError("Choose frames inside the timeline and even output dimensions")
    for text in list(d.texts):
        d.texts.remove(text)
    bpy.ops.file.pack_all()
    for i, im in enumerate(d.images):
        if im.source in {"GENERATED", "VIEWER"}:
            continue
        if im.source != "FILE" or not im.packed_file:
            raise ValueError("Only packed single-file textures are supported")
        im.filepath = f"//maps/{i:04d}" + Path(im.filepath).suffix
        for p in im.packed_files:
            p.filepath = im.filepath
    for i, font in enumerate(d.fonts):
        if font.packed_file:
            font.filepath = f"//fonts/{i:04d}" + Path(font.filepath).suffix
    # Blender records brush origins as weak references even in factory startup.
    paths = []
    d.file_path_foreach(lambda owner, path, meta: paths.append(path))
    if any(paths):
        raise ValueError("Unpacked dependencies remain")
    d.file_path_foreach(
        lambda owner, path, meta: "" if path and not meta.is_readonly else None, flags={"SKIP_PACKED"}
    )
    if any(bpy.utils.blend_paths(absolute=False, packed=False)):
        raise ValueError("External paths remain after clearing weak references")
    r.engine = "CYCLES"
    r.filepath = "//frames/"
    r.use_stamp = False
    if samples is not None:
        s.cycles.samples = samples
    fps = Fraction(r.fps) / Fraction(str(round(r.fps_base, 6)))
    scene = folder / "scene.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(scene), copy=True, compress=True, relative_remap=False)
    job = {
        "scene": digest(scene),
        "width": w,
        "height": h,
        "fps": str(fps),
        "first": start,
        "last": end,
        "chunk": chunk,
        "samples": s.cycles.samples,
        "worker": digest(Path(__file__)),
        "blender": VERSION,
    }
    (folder / "job.json").write_text(json.dumps(job, indent=2) + "\n")


def select_gpu():
    import bpy

    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices()
        except TypeError:
            continue
        for dev in prefs.devices:
            dev.use = dev.type == backend
        if any(dev.use for dev in prefs.devices):
            break
    else:
        raise RuntimeError("No NVIDIA device")
    bpy.context.scene.cycles.device = "GPU"
    print("BACKEND", backend, flush=True)


def render(job):
    import bpy

    s = bpy.context.scene
    r = s.render
    r.use_persistent_data = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.image_settings.compression = 10
    for start in job["todo"]:
        count = min(job["chunk"], job["last"] - start + 1)
        for n in range(count):
            s.frame_set(start + n)
            r.filepath = str(Path(f"f{n:06d}.png").resolve())
            bpy.ops.render.render(write_still=True)
            print("FRAME", start + n, flush=True)
        clip = Path(f"clip_{start}.mp4")
        sp.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-y",
                "-framerate",
                job["fps"],
                "-start_number",
                "0",
                "-i",
                "f%06d.png",
                "-frames:v",
                str(count),
                "-vf",
                "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p",
                "-c:v",
                "libx264",
                "-crf",
                "14",
                "-preset",
                "fast",
                "-threads",
                "4",
                "-x264-params",
                "colorprim=bt709:transfer=bt709:colormatrix=bt709",
                "-video_track_timescale",
                str(Fraction(job["fps"]).numerator),
                "tmp.mp4",
            ],
            check=True,
        )
        Path("tmp.mp4").replace(clip)
        print("CLIP", start, digest(clip), flush=True)
        for n in range(count):
            Path(f"f{n:06d}.png").unlink()


def bootstrap(job):
    # Runs in a fresh Colab VM, under /content. Only validated inputs reach Blender.
    if not shutil.which("ffmpeg"):
        raise RuntimeError("Missing ffmpeg")
    with open("scene.blend", "wb") as out:
        for part in sorted(Path(".").glob("arch_part_*")):
            with part.open("rb") as f:
                shutil.copyfileobj(f, out)
    if digest(Path("scene.blend")) != job["scene"] or digest(Path(__file__)) != job["worker"]:
        raise ValueError("Corrupt upload")
    sp.run(["curl", "-fsSL", "--retry", "2", "--max-time", "180", ARCHIVE, "-o", "b.tar.xz"], check=True)
    if digest(Path("b.tar.xz")) != ARCHIVE_SHA:
        raise ValueError("Invalid Blender download")
    Path("blender").mkdir()
    sp.run(["tar", "-xf", "b.tar.xz", "--strip-components=1", "-C", "blender"], check=True)
    sp.run(
        [
            "blender/blender",
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            "scene.blend",
            "--python-exit-code",
            "1",
            "-P",
            __file__,
            "--",
            "render",
        ],
        check=True,
    )
    print("FINISHED", flush=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        mode, *args = sys.argv[sys.argv.index("--") + 1 :]
        if mode == "prepare":
            prepare(Path(args[0]), *json.loads(args[1]))
        elif mode == "render":
            select_gpu()
            render(json.loads(Path("arch_job.json").read_text()))
    else:
        try:
            bootstrap(json.loads(Path("arch_job.json").read_text()))
        except Exception:
            print("JOB_ERROR", flush=True)
            raise
