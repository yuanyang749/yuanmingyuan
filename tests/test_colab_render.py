"""Offline lifecycle and real media checks. Never contact Colab."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills/blender-architectural-restoration/scripts")
)
import colab
import colab_media as media


class TestColab(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch("colab.time.sleep"))
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(tmp.name)
        self.args = Namespace(profile=Path.cwd(), meter=None, max_minutes=5, gpu="G4")
        with patch("shutil.which", return_value="unused"):
            self.cloud = colab.Colab(self.args)
        self.active = False
        self.capacity = True
        self.events = []
        self.balance = 10
        self.cloud.call = self.fake
        self.job = {"first": 35, "last": 39, "chunk": 2, "fps": "24", "width": 320, "height": 180}
        Path("job.json").write_text(json.dumps(self.job))

    def fake(self, action, *argv, code=""):
        self.events.append(action)
        if action == "usage":
            return f"Current balance: {self.balance} compute units\nUsage rate: {10 if self.active else 0}/hr\nActive assignments: {int(self.active)}"
        if action == "new":
            self.assertEqual(argv, ("--gpu", "G4"))
            if not self.capacity:
                return "NO_CAPACITY"
            self.active = True
            return "Session READY"
        if action == "sessions":
            return (
                f"[{self.cloud.sid}] GPU | Hardware: G4 | Shape: Standard"
                if self.active
                else "No active sessions"
            )
        if action == "upload":
            self.assertTrue(Path(argv[0]).is_file())
            self.assertTrue(argv[1].startswith("content/"))
            return ""
        if action == "download":
            argv[1].write_bytes(Path("remote.mp4").read_bytes())
            return ""
        if action == "exec":
            if "Popen" in code:
                compile(code, "bootstrap", "exec")
                return "STARTED 42"
            if "arch.log" in code:
                return "LAST 38\nCLIP 37 " + media.digest(Path("remote.mp4")) + "\nFINISHED"
            return "CARD NVIDIA RTX PRO 6000 Blackwell"
        if action == "stop":
            self.active = False
            return ""
        self.fail(f"Unexpected command {action}")

    def test_no_capacity_single_try(self):
        self.capacity = False
        self.assertFalse(self.cloud.run(self.args, self.job, [35]))
        self.assertEqual(self.events.count("new"), 1)
        self.assertNotIn("upload", self.events)
        self.assertFalse(colab.OWNER.exists())

    def test_existing_instance_untouched(self):
        self.active = True
        self.assertFalse(self.cloud.run(self.args, self.job, [35]))
        self.assertEqual(self.events, ["usage"])

    def test_interruption_releases_before_finish(self):
        with (
            patch.object(self.cloud, "submit", side_effect=InterruptedError),
            self.assertRaises(InterruptedError),
        ):
            self.cloud.run(self.args, self.job, [35])
        self.assertEqual(self.events.count("stop"), 1)
        self.assertFalse(colab.OWNER.exists())
        self.assertEqual(json.loads(Path("usage.jsonl").read_text())["active"], 0)

    def test_insufficient_time(self):
        self.balance = 0.01
        with self.assertRaisesRegex(RuntimeError, "Insufficient remaining"):
            self.cloud.run(self.args, self.job, [35])
        self.assertFalse(self.active)
        self.assertNotIn("upload", self.events)

    def test_wrong_profile(self):
        colab.OWNER.write_text(json.dumps({"sid": "arch-123456abcdef", "profile": "other"}))
        with self.assertRaisesRegex(ValueError, "profile"):
            self.cloud.release()
        self.assertTrue(colab.OWNER.exists())
        self.assertEqual(self.events, [])

    def test_dry_run_offline(self):
        Path("scene.blend").write_bytes(b"test")
        self.job.update(scene=media.digest(Path("scene.blend")), worker=media.digest(colab.WORKER))
        Path("job.json").write_text(json.dumps(self.job))
        with patch.object(colab, "Colab", side_effect=AssertionError):
            colab.process(Namespace(action="run", audio=None, execute=False))

    def test_transfer_and_resume(self):
        Path("scene.blend").write_bytes(b"scene")
        self.job.update(scene=media.digest(Path("scene.blend")), worker=media.digest(colab.WORKER))
        Path("job.json").write_text(json.dumps(self.job))
        self.assertEqual(media.plan(self.job), {35: 2, 37: 2, 39: 1})
        p = Path("download.part")
        for start, count in media.plan(self.job).items():
            subprocess.run(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-f",
                    "lavfi",
                    "-i",
                    "testsrc2=size=320x180:rate=24",
                    "-frames:v",
                    str(count),
                    "-c:v",
                    "libx264",
                    "-f",
                    "mp4",
                    p,
                ],
                check=True,
            )
            with self.assertRaisesRegex(ValueError, "checksum"):
                media.accept(p, self.job, start, "wrong")
            media.accept(p, self.job, start, media.digest(p))
        media.finish(self.job, None)
        self.assertEqual(json.loads(Path("verified.json").read_text())["frames"], 5)
        media.clip(37).rename("remote.mp4")
        media.clip(37).write_bytes(b"bad")
        self.assertEqual(media.pending(self.job), [37])
        self.assertTrue(self.cloud.run(self.args, self.job, media.pending(self.job)))
        self.assertEqual(self.events.count("download"), 1)
        self.assertLess(self.events.index("download"), self.events.index("stop"))
        self.assertEqual(media.pending(self.job), [])
        Path("job.json").write_text("{}")
        self.assertEqual(media.pending(self.job), [35, 37, 39])


if __name__ == "__main__":
    unittest.main()
