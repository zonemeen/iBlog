
import json, os, pathlib, tempfile, time, unittest
from app import bounded
control = pathlib.Path(tempfile.gettempdir()) / "sv-fault-control"
audit = pathlib.Path(tempfile.gettempdir()) / "sv-fault-audit"
# Approval releases the analysis sandbox. Let the controller arm the new
# generation's first check, without changing production lifecycle behavior.
deadline = time.monotonic() + 20
while not audit.exists() and not control.exists() and time.monotonic() < deadline:
    time.sleep(0.1)
mode = control.read_text().strip() if control.exists() else ""
control.unlink(missing_ok=True)
def record(event):
    with audit.open("a") as f:
        f.write(json.dumps({"event":event,"mode":mode,"pid":os.getpid(),"time":time.time()})+"\n")
record("start")
if mode == "wait":
    time.sleep(45)
elif mode == "oom":
    data = bytearray(2 * 1024 * 1024 * 1024)
elif mode == "disk":
    # /dev/shm is the container's own 64 MiB tmpfs, never the host disk.
    with open("/dev/shm/sv-fault-full", "wb") as f:
        for _ in range(80):
            f.write(b"x" * 1024 * 1024)
record("end")
class Tests(unittest.TestCase):
    def test_existing(self):
        for value in (0, 2, 100, 101):
            with self.subTest(value=value):
                self.assertEqual(bounded(value), value)
    def test_negative(self):
        for value in (-2, -100):
            with self.subTest(value=value):
                self.assertEqual(bounded(value), 0)
if __name__ == "__main__":
    unittest.main()
