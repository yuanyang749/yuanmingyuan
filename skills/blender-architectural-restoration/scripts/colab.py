"""Prepare offline. One explicitly approved allocation per run. Never publish a job directory."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess as sp
import sys
import time
import uuid
from pathlib import Path

import colab_media as media
from colab_scene import digest

WORKER = Path(__file__).resolve().with_name("colab_scene.py")
OWNER = Path("runtime.json")
POLL = """from pathlib import Path
lines=Path('/content/arch.log').read_text(errors='replace').splitlines()
frames=[x for x in lines if x.startswith('FRAME ')]
print('LAST',frames[-1].split()[1] if frames else '-')
for x in lines:
    if x.startswith(('CLIP ','BACKEND ')) or x in ('FINISHED','JOB_ERROR'):print(x)
"""


def prepare(args):
    blender = args.blender or os.getenv("BLENDER") or shutil.which("blender")
    if not blender and sys.platform == "darwin":
        blender = "/Applications/Blender.app/Contents/MacOS/Blender"
    if not blender or not args.scene.is_file():
        raise ValueError("Blender or .blend file missing")
    args.folder.mkdir(parents=True, exist_ok=False)
    options = json.dumps([args.first, args.last, args.chunk, args.samples])
    sp.run(
        [
            blender,
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            args.scene.resolve(),
            "--python-exit-code",
            "1",
            "-P",
            WORKER,
            "--",
            "prepare",
            args.folder.resolve(),
            options,
        ],
        check=True,
    )
    print((args.folder / "job.json").read_text())


class Colab:
    def __init__(self, args):
        self.cli = shutil.which("colab")
        if not self.cli:
            raise ValueError("Install google-colab-cli and sign in first")
        self.env = dict(
            os.environ, COLAB_CLI_ASSIGN_RETRIES="0", COLAB_CLI_REQUEST_TIMEOUT="90", BROWSER="/bin/false"
        )
        self.env.pop("COLAB_DFS_DEFAULT", None)
        if args.profile:
            if not args.profile.is_dir():
                raise ValueError("Missing profile directory")
            self.env["HOME"] = str(args.profile)
        home = Path(self.env["HOME"]).resolve()
        self.profile = hashlib.sha256(os.fsencode(home)).hexdigest()
        self.sid = "arch-" + uuid.uuid4().hex[:12]
        self.meter = args.meter

    def call(self, action, *options, code=""):
        cmd = [self.cli, "--auth", "oauth2", action]
        if action not in ("usage", "sessions"):
            cmd += ["-s", self.sid]
        p = sp.run(
            [*cmd, *options],
            check=False,
            env=self.env,
            text=True,
            input=code,
            stdout=sp.PIPE,
            stderr=sp.STDOUT,
            timeout=150,
        )
        if p.returncode:
            if action == "new" and "Service Unavailable" in p.stdout:
                return "NO_CAPACITY"
            # The CLI can include private endpoint details in tracebacks.
            reason = next(
                (
                    s
                    for s in (
                        "Allocation refused",
                        "Too Many Requests",
                        "Forbidden",
                        "Unauthorized",
                        "Backend rejected",
                        "Timeout",
                    )
                    if s in p.stdout
                ),
                "failed",
            )
            raise RuntimeError(f"colab {action} {reason}")
        return p.stdout

    def usage(self):
        text = self.call("usage")
        m = re.search(
            r"Current balance: ([\d.]+).*?Usage rate: ([\d.]+).*?Active assignments: (\d+)",
            text,
            re.DOTALL,
        )
        if not m:
            raise RuntimeError("Cannot verify account usage")
        return float(m[1]), float(m[2]), int(m[3])

    def record(self, action, gpu):
        if self.meter:
            sp.run(
                [sys.executable, self.meter, action, "-s", self.sid, "-g", gpu],
                env=self.env,
                stdin=sp.DEVNULL,
                stdout=sp.DEVNULL,
                stderr=sp.DEVNULL,
                check=True,
                timeout=90,
            )

    def release(self):
        info = json.loads(OWNER.read_text())
        if info.get("profile") != self.profile:
            raise ValueError("Use the original --profile to check this runtime")
        self.sid = info["sid"]
        if not re.fullmatch(r"arch-[0-9a-f]{12}", self.sid):
            raise ValueError("Invalid session marker")
        try:
            self.record("stop", info["gpu"])
        except (sp.SubprocessError, OSError):
            print("Meter unavailable. Checking CLI directly.")
        for _ in range(3):
            try:
                if f"[{self.sid}]" in self.call("sessions"):
                    self.call("stop")
                else:
                    balance, rate, n = self.usage()
                    if n == 0 and rate == 0:
                        info.update(
                            seconds=round(time.time() - info["start"]),
                            end_balance=balance,
                            balance_change=round(info["balance"] - balance, 2),
                            rate=rate,
                            active=n,
                        )
                        info.pop("profile")
                        with open("usage.jsonl", "a") as f:
                            print(json.dumps(info), file=f)
                        OWNER.unlink()
                        print("RELEASED", info)
                        return
            except (RuntimeError, sp.TimeoutExpired):
                pass
            time.sleep(4)
        raise RuntimeError("CHECK_RELEASE: verify profile and named runtime before any new request")

    def submit(self, job, todo):
        self.call("upload", WORKER, "content/colab_scene.py")
        part = Path("upload.part")
        try:
            with open("scene.blend", "rb") as f:
                i = 0
                while block := f.read(7 * 1024 * 1024):
                    part.write_bytes(block)
                    self.call("upload", part, f"content/arch_part_{i:06d}")
                    i += 1
        finally:
            part.unlink(missing_ok=True)
        fields = ("scene", "worker", "last", "chunk", "fps")
        payload = json.dumps({**{key: job[key] for key in fields}, "todo": todo})
        code = f"""import subprocess,sys
from pathlib import Path
base=Path('/content')
(base/'arch_job.json').write_text({payload!r})
with (base/'arch.log').open('w') as log:
    p=subprocess.Popen(['nohup',sys.executable,'-u','colab_scene.py'],cwd=base,
        stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
print('STARTED',p.pid)
"""
        if "STARTED" not in self.call("exec", code=code):
            raise RuntimeError("Worker launch failed")

    def receive(self, job, todo):
        last = None
        changed = time.monotonic()
        while todo:
            status = self.call("exec", code=POLL)
            match = re.search(r"^LAST (-?\d+|-)$", status, re.MULTILINE)
            if not match:
                raise RuntimeError("No render status")
            if match[1] != last:
                last, changed = match[1], time.monotonic()
                print("FRAME", last, flush=True)
            for index, sha in re.findall(r"^CLIP (-?\d+) ([0-9a-f]{64})$", status, re.MULTILINE):
                i = int(index)
                if i not in todo:
                    continue
                tmp = Path("download.part")
                for attempt in range(3):
                    try:
                        tmp.unlink(missing_ok=True)
                        self.call("download", "content/" + media.clip(i).name, tmp)
                        media.accept(tmp, job, i, sha)
                        break
                    except (RuntimeError, sp.TimeoutExpired, ValueError, sp.CalledProcessError):
                        if attempt == 2:
                            raise
                        time.sleep(3)
                todo.remove(i)
                print("VERIFIED", media.clip(i), len(todo), "remaining", flush=True)
            if todo and (
                "JOB_ERROR" in status or "FINISHED" in status or time.monotonic() - changed > 1200
            ):
                raise RuntimeError("Interrupted worker. Inspect scene and dependencies before resuming.")
            if todo:
                time.sleep(20)

    def run(self, args, job, todo):
        balance, rate, n = self.usage()
        if n or rate:
            print("SKIP_ACTIVE")
            return False
        if balance <= 0:
            raise RuntimeError("Insufficient balance")
        self.record("start", args.gpu)
        info = {
            "sid": self.sid,
            "profile": self.profile,
            "gpu": args.gpu,
            "start": time.time(),
            "balance": balance,
        }
        with OWNER.open("x") as f:
            json.dump(info, f)
        try:
            if args.max_minutes:
                signal.alarm(args.max_minutes * 60)
            reply = self.call("new", "--gpu", args.gpu)
            if reply == "NO_CAPACITY":
                print("NO_CAPACITY")
                return False
            listing = self.call("sessions")
            if not any(
                f"[{self.sid}]" in line and f"Hardware: {args.gpu} " in line
                for line in listing.splitlines()
            ):
                raise RuntimeError("Unconfirmed allocation or unexpected GPU")
            card = self.call(
                "exec",
                code="import subprocess\nprint('CARD',subprocess.check_output(['nvidia-smi','--query-gpu=name','--format=csv,noheader']).decode().strip())\n",
            )
            model = re.search(r"^CARD ([\w .()/-]+)$", card, re.MULTILINE)
            if not model:
                raise RuntimeError("No NVIDIA GPU")
            info["device"] = model[1]
            available, rate, active = self.usage()
            if active != 1 or rate <= 0:
                raise RuntimeError("Cannot isolate the hourly cost")
            info["hourly_rate"] = rate
            print("GPU", model[1], info["hourly_rate"], "CCU/h", flush=True)
            Path("runtime.tmp").write_text(json.dumps(info))
            Path("runtime.tmp").replace(OWNER)
            # Account readings can lag. Reserve cleanup time and bound the client timer.
            seconds = int(min(available, balance) * 3600 / rate) - 30
            if args.max_minutes:
                seconds = min(seconds, args.max_minutes * 60)
            remaining = int(seconds - (time.time() - info["start"]))
            if remaining < 1:
                raise RuntimeError("Insufficient remaining time or balance for upload")
            signal.alarm(min(remaining, 2**31 - 1))
            self.submit(job, todo)
            self.receive(job, todo)
            return True
        finally:
            signal.alarm(0)
            self.release()


def positive(value):
    if int(value) < 1:
        raise argparse.ArgumentTypeError("Must be positive")
    return int(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("prepare", "status", "run", "release", "finish"):
        p = sub.add_parser(action)
        if action == "prepare":
            p.add_argument("scene", type=Path)
            p.add_argument("--blender")
            p.add_argument("--first", type=int)
            p.add_argument("--last", type=int)
            p.add_argument("--chunk", type=positive, default=48)
            p.add_argument("--samples", type=positive)
        p.add_argument("folder", type=Path)
        if action in ("run", "release"):
            p.add_argument("--profile", type=Path)
            p.add_argument("--meter", type=Path)
        if action in ("run", "finish"):
            p.add_argument("--audio", type=Path)
        if action == "run":
            p.add_argument("--gpu", required=True, choices=["G4", "L4", "T4", "A100", "H100"])
            p.add_argument("--max-minutes", type=positive)
            p.add_argument("--execute", action="store_true", help="Allow upload and GPU allocation")
    args = parser.parse_args()
    os.umask(0o077)
    if args.action == "prepare":
        return prepare(args)
    for name in ("profile", "meter", "audio"):
        if getattr(args, name, None):
            setattr(args, name, getattr(args, name).resolve())
    os.chdir(args.folder)
    with open(".lock", "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("BUSY")
            return
        process(args)


def process(args):
    if args.action == "release":
        if OWNER.exists():
            Colab(args).release()
        else:
            print("No owned session")
        return
    job = json.loads(Path("job.json").read_text())
    todo = media.pending(job)
    print("PENDING", len(todo), "/", len(media.plan(job)), todo)
    if OWNER.exists():
        raise RuntimeError("CHECK_RELEASE: reconcile previous attempt first")
    if args.action == "status":
        return
    media.audio_check(args.audio, job)
    if args.action == "run":
        if todo:
            if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
                raise ValueError("Missing FFmpeg tools")
            if digest(Path("scene.blend")) != job["scene"] or digest(WORKER) != job["worker"]:
                raise ValueError("Changed scene or renderer. Prepare a new folder.")
        if not args.execute:
            print("DRY_RUN: no allocation or upload")
            return
        if todo and not Colab(args).run(args, job, todo):
            return
    media.finish(job, args.audio)


def interrupt(signum, frame):
    raise InterruptedError(f"Stopped by signal {signum}")


if __name__ == "__main__":
    for sig in (signal.SIGTERM, signal.SIGALRM, signal.SIGHUP):
        signal.signal(sig, interrupt)
    main()
