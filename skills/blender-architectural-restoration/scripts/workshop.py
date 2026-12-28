# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: MIT
"""Offline CLI for briefs, inspection, estimates and a self-contained static gallery."""

import argparse, hashlib, json, os, shutil, statistics, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = {
    "wire": "线框",
    "clay": "灰模",
    "material": "材质",
    "light": "布光",
    "environment": "环境",
    "final": "成片预览",
}
STUDIES = {
    "hall": (
        "五开间样殿",
        "沿着屋脊向下看。檐口的曲线、斗栱承托和柱脚接触在灰模里是否成立？",
    ),
    "lotus": ("夏荷", "先看瓣尖是否出现硬折，再检查花丝和花药有没有落在焦外。"),
    "fish": ("游鱼", "先看两尾鱼的轮廓，再打开环境，检查折射是否盖住鳞片。"),
    "peach": ("春桃", "观察花梗如何连接枝条，近处花瓣与远处枝叶能否分开。"),
    "trees": ("林木", "比较阔叶树和垂柳的分叉与透光，留意草坡、水线和树根。"),
    "table": ("漆木长案", "看横枨、牙头和桌腿的交接。加回青釉瓶后再检查承托面。"),
    "vase": ("青釉瓶", "从轮廓过渡到釉面高光，检查瓶口厚度与底足接触。"),
}


def blender(args):
    b = args.blender or os.environ.get("BLENDER") or shutil.which("blender")
    if not b and sys.platform == "darwin":
        b = "/Applications/Blender.app/Contents/MacOS/Blender"
    return b


def doctor(args):
    b = blender(args)
    status = {
        "python": sys.version.split()[0],
        "blender": None,
        "ffmpeg": bool(shutil.which("ffmpeg")),
        "ffprobe": bool(shutil.which("ffprobe")),
    }
    if b and shutil.which(b):
        status["blender"] = subprocess.check_output(
            [b, "--version"], text=True, timeout=30
        ).splitlines()[0]
    status["libx264"] = status["ffmpeg"] and "libx264" in subprocess.check_output(
        ["ffmpeg", "-hide_banner", "-encoders"], text=True
    )
    print(json.dumps(status, ensure_ascii=False))
    if (
        not status["blender"]
        or args.video
        and not all(status[k] for k in ("ffmpeg", "ffprobe", "libx264"))
    ):
        raise SystemExit(1)


def brief(args):
    text = args.idea.strip()
    if not text:
        raise SystemExit("请提供场景描述")
    keys = [
        k
        for k, words in {
            "hall": "殿 亭 建筑 宅 廊",
            "trees": "林 柳 树 草",
            "lotus": "荷 莲",
            "fish": "鱼 池 水",
            "peach": "桃 花枝",
            "table": "桌 案 家具",
            "vase": "瓶 釉 瓷 产品 器物",
        }.items()
        if any(word in text for word in words.split())
    ]
    notes = (
        "\n".join(f"- {STUDIES[k][0]} · {STUDIES[k][1]}" for k in keys)
        or "- 先检查轮廓、支点和最接近相机的表面。"
    )
    lines = [
        "# 场景任务书",
        text,
        "## 证据与范围",
        "补录参考来源、年代、已知尺寸、推演区域。以米为单位，主光、环境和机位先由参考确定。",
        "## 试拍顺序",
        notes,
        "## 验收",
        "先存源文件副本。建立中景和最难的遮挡机位，记录焦距、曝光和种子。按授权范围决定是否出图。",
        f"本轮预算 {args.minutes} 分钟。先检查灰模，再查材质与环境。每轮只改一个主因，保留同帧证据。预算不足就记录剩余项，禁止擅自启动整片渲染。",
    ]
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / "BRIEF.md").write_text("\n\n".join(lines) + "\n", encoding="utf8")
    print(args.out / "BRIEF.md")


def load(folder):
    r = json.loads((folder / "report.json").read_text(encoding="utf8"))
    seen = set()
    if not r["complete"]:
        raise ValueError(f"{folder.name} 未完成，请先检查记录")
    for row in r["results"]:
        key = (row["frame"], row["mode"])
        name = "%06d-%s.png" % key
        if key in seen or row["mode"] not in LABELS or name != row["file"]:
            raise ValueError("重复或非法图像记录")
        seen.add(key)
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError("图像已变化 " + name)
    if seen != {(f, m) for f in r["frames"] for m in r["passes"]}:
        raise ValueError("缺少帧或模式")
    return r


def review(args):
    r = load(args.folder)
    ref = load(args.baseline) if args.baseline else None
    old = {(x["frame"], x["mode"]): x for x in ref["results"]} if ref else {}
    diff = False
    notes = [
        "# 静帧复核",
        f"{r['width']} × {r['height']} · {r['fps']:g} fps · {r['samples']} samples · seed {r['seed']}",
        "以下为图像检测与参数对照。构图、史实、闪烁仍需独立复核。",
    ]
    for x in r["results"]:
        msg = x["issue"] or "亮度初筛无报警"
        if ref:
            prev = old.get((x["frame"], x["mode"]))
            mismatch = [
                k
                for k in ("fps", "width", "height", "seed", "samples", "blender")
                if r[k] != ref[k]
            ]
            if prev:
                mismatch += [
                    k
                    for k in (
                        "matrix",
                        "lens",
                        "projection",
                        "sensor",
                        "shift",
                        "exposure",
                        "transform",
                        "look",
                        "focus",
                    )
                    if x[k] != prev[k]
                ]
            if not prev or mismatch:
                msg += " · 仅并排，" + (", ".join(mismatch) or "无基准帧")
                diff = True
            else:
                msg += " · 参数一致，" + (
                    "文件相同"
                    if prev["sha256"] == x["sha256"]
                    else "文件有变化，复核三个固定角点"
                )
        notes.append(
            f"- [{x['camera']} · {x['frame']} · {LABELS[x['mode']]}]({x['file']})　{x['elapsed']} 秒　{msg}"
        )
    notes += [
        "",
        "## 独立观察",
        "记录帧号、画面位置、证据、单项修复、复测结果及未验证内容。",
    ]
    with (args.folder / "QA.md").open("x", encoding="utf8") as f:
        f.write("\n".join(notes) + "\n")
    print("仅并排" if diff else "已生成 QA.md")
    if any(x["issue"] for x in r["results"]):
        raise SystemExit(2)


def run(args):
    b = blender(args)
    if not b or not shutil.which(b):
        raise SystemExit("请先运行 doctor，指定 Blender")
    if (
        args.folder.exists()
        or not args.source.is_file()
        or args.source.suffix.lower() != ".blend"
    ):
        raise SystemExit("需要已有 blend 和全新输出目录")
    if args.baseline:
        load(args.baseline)
    base = [
        b,
        "-b",
        "--factory-startup",
        "--disable-autoexec",
        str(args.source.resolve()),
        "--python-exit-code",
        "1",
        "-P",
    ]
    result = subprocess.run(
        base + [str(ROOT / "scripts/check.py")], stdout=subprocess.PIPE, text=True
    )
    audits = [
        json.loads(line.removeprefix("ARCH_CHECK "))
        for line in result.stdout.splitlines()
        if line.startswith("ARCH_CHECK ")
    ]
    if result.returncode or not audits:
        print(result.stdout[-1500:], file=sys.stderr)
        raise SystemExit("工程检查失败")
    if any(x["warnings"] for x in audits):
        print([x["warnings"] for x in audits], file=sys.stderr)
    flags = [
        value
        for k in ("frames", "passes", "width", "samples", "seed", "minutes")
        for value in ("--" + k, str(getattr(args, k)))
    ]
    subprocess.run(
        base
        + [
            str(ROOT / "scripts/render_passes.py"),
            "--",
            str(args.folder.resolve()),
            *flags,
        ],
        check=True,
    )
    (args.folder / "audit.json").write_text(
        json.dumps(audits, ensure_ascii=False, indent=2), encoding="utf8"
    )
    review(args)


def gallery(args):
    cards = []
    sources = []
    for folder in args.inputs:
        r = load(folder)
        for frame in r["frames"]:
            rows = [row for row in r["results"] if row["frame"] == frame]
            x = rows[0]
            group = x["subject"]
            title, hint = STUDIES.get(
                group, (x["camera"], "先看主体轮廓，再检查表面、焦点和接触阴影。")
            )
            sources.append(folder)
            cards.append(
                dict(
                    title=title,
                    hint=hint,
                    frame=frame,
                    lens=round(x["lens"], 1),
                    seed=r["seed"],
                    width=r["width"],
                    height=r["height"],
                    samples=r["samples"],
                    views=[
                        dict(
                            label=LABELS[y["mode"]],
                            file=y["file"],
                            cost=y["elapsed"],
                            issue=y["issue"],
                        )
                        for y in rows
                    ],
                )
            )
    args.out.mkdir(parents=True, exist_ok=False)
    for i, (folder, card) in enumerate(zip(sources, cards)):
        for v in card["views"]:
            name = str(i) + "-" + v["file"]
            shutil.copyfile(folder / v["file"], args.out / name)
            v["file"] = name
    template = (ROOT / "assets/gallery.html").read_text(encoding="utf8")
    data = json.dumps(cards, ensure_ascii=False).replace("<", "\\u003c")
    (args.out / "index.html").write_text(
        template.replace("/*STUDIES*/", data), encoding="utf8"
    )
    print(args.out / "index.html")


def budget(args):
    r = load(args.folder)
    costs = [x["elapsed"] for x in r["results"] if x["mode"] == "final"]
    if not costs:
        raise SystemExit("需要 final 样本")
    t = statistics.median(costs)
    print(
        json.dumps(
            dict(
                width=r["width"],
                height=r["height"],
                samples=r["samples"],
                observations=len(costs),
                median_seconds=t,
                frames=args.frames,
                extra_percent=args.extra,
                hours=round(t * args.frames * (1 + args.extra / 100) / 3600, 4),
            ),
            ensure_ascii=False,
        )
    )
    print(
        "仅适用于同设备、同分辨率、同采样的同类镜头。不同镜头分组实测，不含合成与重启。"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    commands = cli.add_subparsers(required=True)

    def cmd(fn):
        p = commands.add_parser(fn.__name__)
        p.set_defaults(run=fn)
        return p

    p = cmd(doctor)
    p.add_argument("--blender")
    p.add_argument("--video", action="store_true")
    p = cmd(brief)
    p.add_argument("idea")
    p.add_argument("out", type=Path)
    p.add_argument("--minutes", type=int, default=30)
    p = cmd(run)
    p.add_argument("source", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--blender")
    p.add_argument("--baseline", type=Path)
    p.add_argument("--frames", default="mid")
    p.add_argument("--passes", default=",".join(LABELS))
    p.add_argument("--width", type=int, default=640)
    p.add_argument("--samples", type=int, default=6)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--minutes", type=int, default=15)
    p = cmd(review)
    p.add_argument("folder", type=Path)
    p.add_argument("--baseline", type=Path)
    p = cmd(budget)
    p.add_argument("folder", type=Path)
    p.add_argument("frames", type=int)
    p.add_argument("--extra", type=float, default=0)
    p = cmd(gallery)
    p.add_argument("out", type=Path)
    p.add_argument("inputs", type=Path, nargs="+")
    a = cli.parse_args()
    if (
        getattr(a, "minutes", 1) < 1
        or (a.run == budget and a.frames < 1)
        or not 0 <= getattr(a, "extra", 0) < float("inf")
    ):
        cli.error("检查预算、帧数与返工比例")
    a.run(a)
