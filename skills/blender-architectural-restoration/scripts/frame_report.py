#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: MIT
"""从正数毫秒间隔数组或带列名的实时 ticks 统计帧时间，输出 JSON。

秒窗 (s, s+1] 按完成时刻计帧，尾段单列。P95 取升序第 ceil(0.95*N) 项。
--check 仅检查每个完整秒达到目标，不证明显示器实际呈现或每帧稳定。
"""
import argparse
import json
import math
from collections import Counter
from pathlib import Path


def number(x):
    if type(x) not in (int, float) or not math.isfinite(x) or x < 0:
        raise ValueError("时间须为非负有限数字，单位毫秒")
    return x


def report(data, target, live=False):
    if not math.isfinite(target) or target <= 0:
        raise ValueError("目标帧率须为正的有限数字")
    ticks = isinstance(data, dict)
    if ticks:
        if data.get("capture") is not False:
            raise ValueError("仅接受标明 capture=false 的实时记录")
        columns = data.get("columns")
        if not isinstance(columns, list) or columns[:2] != ["elapsedMs", "renderIntervalMs"]:
            raise ValueError("ticks 前两列须为 elapsedMs、renderIntervalMs")
        data = data.get("ticks")
    if not isinstance(data, list) or not data:
        raise ValueError("需要非空毫秒间隔数组或 ticks 记录")

    frames, by_second = [], Counter()
    elapsed = last_draw = 0
    for row in data:
        if ticks:
            if not isinstance(row, list) or len(row) < 2:
                raise ValueError("ticks 每行至少需要两列")
            end, dt = map(number, row[:2])
            if end <= elapsed:
                raise ValueError("elapsedMs 须严格递增")
            elapsed = end
            if dt == 0:  # 回调未提交新帧，保留等待时间
                continue
            if abs(end - last_draw - dt) > 0.016:  # 两列各自四舍五入到 0.01 ms
                raise ValueError("间隔与上次提交后的实际经过时间不符")
        else:
            dt = number(row)
            if not dt:
                raise ValueError("帧间隔须为正数")
            elapsed += dt
        if round(elapsed, 6) <= round(last_draw, 6):
            raise ValueError('提交间隔低于计时精度')
        last_draw = elapsed
        frames.append(dt)
        by_second[math.ceil(round(elapsed, 6) / 1000)] += 1

    if not frames:
        raise ValueError("未记录到提交的帧")
    duration = round(elapsed, 6)
    seconds, tail_ms = divmod(duration, 1000)
    seconds = int(seconds)
    tail_frames = by_second.pop(seconds + 1, 0)
    # 达标秒之间的空档包括整秒没有提交的卡顿。
    ranges = []
    start = 0
    for end, count in by_second.items():
        if count >= target:
            if end - 1 > start:
                ranges.append([start, end - 1])
            start = end
    if start < seconds:
        ranges.append([start, seconds])
    minimum = min(by_second.values()) if seconds and len(by_second) == seconds else 0
    return {
        "frames": len(frames), "duration_ms": duration, "target_fps": target,
        "avg_fps": round(1000 * len(frames) / duration, 2),
        "p95_ms": sorted(frames)[math.ceil(.95 * len(frames)) - 1], "max_ms": max(frames),
        "full_seconds": seconds, "min_fps": minimum if seconds else None,
        "below_target_seconds": sum(b - a for a, b in ranges),
        "below_target_ranges_s": ranges, "tail_ms": round(tail_ms, 6), "tail_frames": tail_frames,
        "full_seconds_pass": not ranges if seconds and (ticks or live) else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--target", type=float, default=30, help="每完整秒帧数下限，默认 30")
    parser.add_argument("--live", action="store_true", help="确认数组来自非录屏的实时提交计时")
    parser.add_argument("--check", action="store_true", help="不达标或证据不足返回 1，无效输入返回 2")
    args = parser.parse_args()
    try:
        result = report(json.loads(args.log.read_text(encoding="utf-8")), args.target, args.live)
    except (ValueError, OSError, OverflowError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False))
    if args.check and not result["full_seconds_pass"]:
        raise SystemExit(1)
