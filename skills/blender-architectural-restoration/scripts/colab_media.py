"""Local checkpoints and H.264 delivery. No Colab connection needed."""

import json
import subprocess as sp
from fractions import Fraction
from pathlib import Path

from colab_scene import digest


def streams(path, count=False):
    cmd = ["ffprobe", "-v", "error", "-show_streams", "-of", "json"]
    if count:
        cmd.append("-count_frames")
    return json.loads(sp.check_output([*cmd, path]))["streams"]


def audio_check(audio, job):
    if not audio:
        return
    track = next((s for s in streams(audio) if s["codec_type"] == "audio"), None)
    if (
        not track
        or abs(float(track["duration"]) * Fraction(job["fps"]) - (job["last"] - job["first"] + 1)) > 1
    ):
        raise ValueError("Provide a local mix matching the requested frame range within one frame")


def video_check(path, job, count):
    tracks = streams(path, True)
    v = tracks[0]
    fps = Fraction(job["fps"])
    if (
        v["codec_name"] != "h264"
        or v["pix_fmt"] != "yuv420p"
        or (v["width"], v["height"]) != (job["width"], job["height"])
        or int(v["nb_read_frames"]) != count
        or Fraction(v["avg_frame_rate"]) != fps
        or abs(float(v["duration"]) * fps - count) > 0.01
    ):
        raise ValueError(f"Invalid clip: {path.name}")
    return tracks


def plan(job):
    return {
        i: min(job["chunk"], job["last"] - i + 1)
        for i in range(job["first"], job["last"] + 1, job["chunk"])
    }


def clip(start):
    return Path(f"clip_{start}.mp4")


def pending(job):
    result = []
    key = digest(Path("job.json"))
    for i in plan(job):
        p = clip(i)
        receipt = p.with_suffix(".sha256")
        if (
            not p.is_file()
            or not receipt.is_file()
            or receipt.read_text().strip() != f"{key} {digest(p)}"
        ):
            result.append(i)
    return result


def accept(tmp, job, i, expected):
    if digest(tmp) != expected:
        raise ValueError("Download checksum mismatch")
    video_check(tmp, job, plan(job)[i])
    dest = tmp.replace(clip(i))
    dest.with_suffix(".sha256").write_text(f"{digest(Path('job.json'))} {expected}\n")


def finish(job, audio):
    if pending(job):
        raise ValueError("Incomplete clips")
    audio_check(audio, job)
    total = job["last"] - job["first"] + 1
    Path("concat.txt").write_text("".join(f"file '{clip(i)}'\n" for i in plan(job)))
    inputs = (
        ["-i", audio, "-map", "0:v", "-map", "1:a:0", "-c:a", "aac", "-ar", "48000", "-b:a", "256k"]
        if audio
        else ["-an"]
    )
    tmp = Path("render.tmp.mp4")
    ff = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-y"]
    sp.run(
        [
            *ff,
            "-f",
            "concat",
            "-safe",
            "1",
            "-i",
            "concat.txt",
            *inputs,
            "-map_metadata",
            "-1",
            "-c:v",
            "copy",
            "-movflags",
            "+faststart",
            tmp,
        ],
        check=True,
    )
    tracks = video_check(tmp, job, total)
    if audio and (
        len(tracks) != 2
        or tracks[1]["codec_name"] != "aac"
        or abs(float(tracks[1]["duration"]) - float(tracks[0]["duration"]))
        > max(0.025, 1 / float(Fraction(job["fps"])))
    ):
        raise ValueError("Audio duration mismatch")
    sp.run([*ff, "-i", tmp, "-f", "null", "-"], check=True)
    indices = sorted({0, total // 2, total - 1})
    select = "+".join(f"eq(n\\,{i})" for i in indices)
    sp.run(
        [
            *ff,
            "-i",
            tmp,
            "-vf",
            f"select={select},scale=480:-2,tile={len(indices)}x1",
            "-frames:v",
            "1",
            "-q:v",
            "2",
            "review.jpg",
        ],
        check=True,
    )
    out = tmp.replace("render.mp4")
    report = {
        "frames": total,
        "fps": job["fps"],
        "seconds": float(tracks[0]["duration"]),
        "width": job["width"],
        "height": job["height"],
        "audio": bool(audio),
        "sha256": digest(out),
    }
    Path("verified.json").write_text(json.dumps(report, indent=2) + "\n")
    print("VERIFIED", out.resolve(), report)
