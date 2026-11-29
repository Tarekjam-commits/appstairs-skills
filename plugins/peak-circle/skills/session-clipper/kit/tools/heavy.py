"""One heavy job at a time on this Mac (Tarek, 4 Nov 2026: two video jobs at once pushed memory to ~50 GB on an
18 GB laptop; it froze and restarted). Renders, mattes, whisper and voice clean-up all go through here.

  python3 tools/heavy.py <command ...>      queue, then run the command
  from heavy import run_heavy               same from Python (ep.py uses it)

- Queue: a file lock; a second job waits its turn instead of running beside the first.
- Start gate: waits until the Mac has at least MIN_FREE_START % memory free.
- Guard: if free memory drops under MIN_FREE_KILL % while the job runs, the job is stopped (whole process group)
  and the call fails with a clear message. A failed render can be re-run; a frozen Mac can't.
"""
import fcntl, os, re, signal, subprocess, sys, time

LOCK = os.path.expanduser("~/.cache/heavy-job.lock")
MIN_FREE_START = int(os.environ.get("HEAVY_MIN_FREE_START", "35"))  # % free before a job may start
MIN_FREE_KILL = int(os.environ.get("HEAVY_MIN_FREE_KILL", "12"))    # % free under which the job is stopped
POLL = 3


def free_pct():
    out = subprocess.run(["memory_pressure"], capture_output=True, text=True).stdout
    m = re.search(r"free percentage:\s*(\d+)%", out)
    return int(m.group(1)) if m else 100


def _say(msg):
    print(f"[heavy] {msg}", file=sys.stderr, flush=True)


def run_heavy(cmd, check=True, **kw):
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    fh = open(LOCK, "a+")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        fh.seek(0); who = fh.read().strip().splitlines()[-1:] or ["?"]
        _say(f"another heavy job is running ({who[0]}); waiting for it to finish")
        fcntl.flock(fh, fcntl.LOCK_EX)
    try:
        fh.seek(0); fh.truncate(); fh.write(f"pid {os.getpid()}: {' '.join(map(str, cmd))[:160]}\n"); fh.flush()
        waited = 0
        while (f := free_pct()) < MIN_FREE_START:
            if waited % 30 == 0:
                _say(f"only {f}% memory free, waiting for {MIN_FREE_START}% before starting")
            time.sleep(POLL); waited += POLL
        p = subprocess.Popen(cmd, start_new_session=True, **kw)
        while p.poll() is None:
            time.sleep(POLL)
            if (f := free_pct()) < MIN_FREE_KILL:
                os.killpg(p.pid, signal.SIGTERM); time.sleep(5)
                if p.poll() is None:
                    os.killpg(p.pid, signal.SIGKILL)
                p.wait()
                raise RuntimeError(f"stopped to protect the Mac: memory free fell to {f}% (limit {MIN_FREE_KILL}%). "
                                   "Close other heavy apps or lower --concurrency, then re-run.")
        if check and p.returncode:
            raise subprocess.CalledProcessError(p.returncode, cmd)
        return p
    finally:
        fh.seek(0); fh.truncate(); fh.flush()
        fcntl.flock(fh, fcntl.LOCK_UN); fh.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    try:
        sys.exit(run_heavy(sys.argv[1:], check=False).returncode)
    except RuntimeError as e:
        _say(str(e)); sys.exit(75)
