#!/usr/bin/python3
"""Blender, on another machine when that one is free. Takes the same arguments as blender and stands in for it:

    BLENDER=tools/blender_away.py          what the art tools here use when BLENDER is not set
    tools/blender_away.py --away-status    would a job go to the other machine now, and if not, why

The other machine's name stands in ~/.config/dow4/blender-host (or env BLENDER_HOST; "local" = never). Without a name
every job runs here, as if this file were blender itself.

A job goes there only when the machine answers, no game runs on it, it has a free slot and enough memory, and its
Blender is the same version. In every other case it runs here. A game started there while a job runs, or a lost
connection (the machine was put to sleep), stops the job there, and it runs again from the start here. So a job must
be fit to be started twice: read its input, write its result.

The other machine needs: the same user name and home path, ssh in both directions without a password, sshfs, bwrap,
systemd. It sees ~/workspace, ~/.cache, the Hermes scratch folder and /tmp of THIS machine under their own paths, so
results land here and nothing has to be copied. Its own Blender build is used, from the same path. Blender's user folder
(BLENDER_USER_RESOURCES or ~/.config/blender/<version>) goes along as a copy: what a job changes in there is lost.
The job gets the lowest priority there. To keep jobs off that machine for a while: touch ~/.config/dow4/no-blender on it.

Other env: BLENDER_LOCAL  the real blender (default ~/.cache/campaign-shots/blender-5.3.1-linux-x64/blender)
           AWAY_SLOTS     jobs at a time there, all callers together (default 5)
Exit code and output are Blender's own; lines of this script go to stderr and start with "away:".
"""
import json
import os
import re
import signal
import socket
import subprocess
import sys
import threading
import time

HOME = os.path.expanduser("~")
BLENDER = os.environ.get("BLENDER_LOCAL") or HOME + "/.cache/campaign-shots/blender-5.3.1-linux-x64/blender"
SHARED = [HOME + "/workspace", HOME + "/.cache", HOME + "/.hermes/cache/scratch", "/tmp"]
MARK = "@@away "
BEAT = 4          # seconds between signs of life to the other side
SILENCE = 20      # the other side stops the job after this long without one

# ---------------------------------------------------------------------------------------------------------------------
# What runs on the other machine. It is sent over with every job, so there is nothing to install or to keep in step.
FAR = r'''
import fcntl, json, os, re, shlex, shutil, signal, subprocess, sys, tempfile, threading, time
job = json.loads(sys.stdin.buffer.readline())
HOME = os.path.expanduser("~")
base = HOME + "/.cache/dow4-away"
last = [time.time()]
gone = [False]

def say(what):
    sys.stderr.flush()
    os.write(2, ("\n@@away " + what + "\n").encode())

def listen():
    while sys.stdin.buffer.readline():
        last[0] = time.time()
    gone[0] = True

def game():
    """The name of a running game, or None."""
    try:      # a test in the sandbox of tools/box_away.sh has no window and leaves room: it does not count
        os.kill(int(open("/run/user/%d/dow4-away.pid" % os.getuid()).read()), 0)
        test = True
    except (OSError, ValueError):
        test = False
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            args = open("/proc/%s/cmdline" % pid, "rb").read().split(b"\0")
        except OSError:
            continue
        a = [x.decode("utf-8", "replace") for x in args if x]
        if not a or test and ("AppId=2272360" in a or os.path.basename(a[0]) in ("gamescope", "gamescope-wl", "gamescopereaper") or a[0].endswith(("DoW4Test.exe", "UnityCrashHandler64.exe"))):
            continue
        # Steam starts every game, native or Proton, through "reaper SteamLaunch AppId=<n>"
        if "SteamLaunch" in a:
            return next((x for x in a if x.startswith("AppId=")), "a Steam game")
        if os.path.basename(a[0]) in ("gamescope", "gamescope-wl"):
            return "gamescope"
        # games outside Steam (Lutris, Heroic, plain wine); C:\windows is wine itself
        if re.match(r"(?i)^[a-z]:\\", a[0]) and a[0].lower().endswith(".exe") and not a[0].lower().startswith("c:\\windows"):
            return a[0].split("\\")[-1]
    return None

def why_not():
    if os.path.exists(HOME + "/.config/dow4/no-blender"):
        return "switched off there (~/.config/dow4/no-blender)"
    g = game()
    if g:
        return "a game is running there (%s)" % g
    free = int(re.search(r"MemAvailable:\s+(\d+)", open("/proc/meminfo").read()).group(1)) // 1048576
    if free < 14:
        return "only %d GB of memory free there" % free
    if not os.access(job["blender"], os.X_OK):
        return "no " + job["blender"] + " there"
    return None

def slot():
    os.makedirs(base, exist_ok=True)
    for i in range(job["slots"]):
        f = open(base + "/slot%d" % i, "w")
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return f
        except OSError:
            f.close()
    return None

no = why_not()
held = None if no else slot()
if not no and not held:
    no = "all %d slots there are taken" % job["slots"]
if no:
    say("no " + no)
    sys.exit(0)
if job["ask"]:
    say("yes")
    sys.exit(0)

for d in os.listdir(base):   # left by a job that was cut off hard (power, reboot)
    p = base + "/" + d
    if d[:2] not in ("m-", "u-") or os.path.exists("/proc/" + d[2:].split("-")[0]):
        continue
    if d[0] == "u":
        shutil.rmtree(p, ignore_errors=True)
    else:
        subprocess.run(["fusermount3", "-uz", p], stderr=subprocess.DEVNULL)
        try:
            os.rmdir(p)
        except OSError:
            pass
mnt = tempfile.mkdtemp(prefix="m-%d-" % os.getpid(), dir=base)
os.makedirs(base + "/nv", exist_ok=True)

def unmount():
    for lazy in ([], [], [], ["-z"]):
        if subprocess.run(["fusermount3", "-u"] + lazy + [mnt], stderr=subprocess.DEVNULL).returncode == 0:
            break
        time.sleep(0.5)
    try:
        os.rmdir(mnt)
    except OSError:
        pass

opts = "BatchMode=yes,ConnectTimeout=8,ServerAliveInterval=5,ServerAliveCountMax=3"
h = subprocess.run(["sshfs", "--help"], capture_output=True, text=True)
if "no_contain_symlinks" in h.stdout + h.stderr:   # newer sshfs refuses absolute links; inside the box they point to the right place
    opts += ",no_contain_symlinks"
m = subprocess.run(["sshfs", job["back"] + ":/", mnt, "-o", opts],
                   stdin=subprocess.DEVNULL, capture_output=True, text=True)
if m.returncode:
    os.rmdir(mnt)
    say("no cannot reach the files of %s from there: %s" % (job["back"], m.stderr.strip()[-200:]))
    sys.exit(0)

threading.Thread(target=listen, daemon=True).start()
# Blender's user folder (settings, add-ons) as a copy that is thrown away afterwards: at every start Blender may take
# an add-on's Python packages out and put them back, which over the network half fails and leaves the folder broken
user = tempfile.mkdtemp(prefix="u-%d-" % os.getpid(), dir=base)
ok = True
if job["userdirs"] == ["."]:      # the standing folder is big: kept here, brought up to date, cloned for the job
    kept = base + "/user" + job["user"].replace("/", "-")
    with open(base + "/user.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        ok = subprocess.run(["rsync", "-a", "--delete", "-e", "ssh -o BatchMode=yes", job["back"] + ":" + job["user"] + "/", kept + "/"],
                            stdin=subprocess.DEVNULL).returncode in (0, 24)     # 24: a file went away meanwhile
        ok = ok and subprocess.run(["cp", "-a", "--reflink=auto", kept + "/.", user]).returncode == 0
elif job["user"]:
    src = subprocess.Popen(["ssh", "-o", "BatchMode=yes", job["back"], "tar -C " + shlex.quote(job["user"]) + " -cf - "
                            + " ".join(job["userdirs"])], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
    ok = subprocess.run(["tar", "-C", user, "-xf", "-"], stdin=src.stdout).returncode == 0
    ok = src.wait() == 0 and ok
if gone[0] or not ok:
    unmount()
    shutil.rmtree(user, ignore_errors=True)
    say("no cannot copy Blender's user folder")
    os._exit(0)
box = ["bwrap", "--die-with-parent", "--unshare-pid", "--ro-bind", "/", "/", "--dev-bind", "/dev", "/dev", "--proc", "/proc", "--tmpfs", HOME]
for p in job["shared"]:
    if os.path.isdir(mnt + p):
        box += ["--bind", mnt + p, p]
prog = os.path.dirname(job["blender"])
tmp = HOME + "/.away-tmp"
inside = HOME + "/.away-user"
box += ["--ro-bind", prog, prog, "--bind", base + "/nv", HOME + "/.nv", "--bind", user, inside, "--tmpfs", tmp, "--chdir", job["cwd"], "--"]
env = dict(job["env"], HOME=HOME, TMPDIR=tmp, XDG_RUNTIME_DIR=os.environ.get("XDG_RUNTIME_DIR", "/run/user/%d" % os.getuid()),
           BLENDER_USER_RESOURCES=inside)
env.setdefault("PATH", "/usr/bin:/bin")
cmd = ["systemd-run", "--user", "--scope", "--quiet", "--collect", "-p", "MemoryMax=12G", "-p", "MemorySwapMax=0", "-p", "CPUWeight=idle",
       "nice", "-n", "19", "ionice", "-c", "3"] + box + [job["blender"]] + job["args"]
say("start")
p = subprocess.Popen(cmd, env=env, stdin=subprocess.DEVNULL, start_new_session=True)
stop, look = None, 0
try:
    while p.poll() is None:
        time.sleep(0.1)
        now = time.time()    # the wall clock on purpose: it jumps when the machine wakes up
        if gone[0]:
            stop = "gone"
        elif now - last[0] > job["silence"]:
            stop = "silence"
        elif now - look > 3:
            look = now
            g = game()
            if g:
                stop = "yield a game was started there (%s)" % g
        if stop:
            break
finally:
    if p.poll() is None:
        os.killpg(p.pid, signal.SIGKILL)
        p.wait()
    unmount()     # writes everything back; only then is the result reported
    shutil.rmtree(user, ignore_errors=True)
if stop:
    say(stop)
else:
    say("rc %d" % (p.returncode if p.returncode >= 0 else 128 - p.returncode))
os._exit(0)     # the listening thread still sits in a read
'''


def log(text):
    print("away: " + text, file=sys.stderr, flush=True)


def here(args):
    try:
        os.execv(BLENDER, [BLENDER] + args)
    except OSError as e:
        sys.exit("away: cannot start %s: %s" % (BLENDER, e))


def host():
    h = os.environ.get("BLENDER_HOST")
    if h is None:
        try:
            h = open(HOME + "/.config/dow4/blender-host").read().strip()
        except OSError:
            h = ""
    return "" if h in ("", "local", socket.gethostname().split(".")[0]) else h


def shared(path):
    return any(path == s or path.startswith(s + "/") for s in SHARED)


def not_visible(args):
    """A path of this job which the other machine would not see (or would see its own version of), or None."""
    for a in [os.getcwd()] + args + os.environ.get("PYTHONPATH", "").split(":") + [os.environ.get("BLENDER_USER_RESOURCES", "")]:
        for p in {a, a.partition("=")[2]}:
            # a file still to be written counts too: over there it would be lost with the job
            if p.startswith("/") and os.path.exists(os.path.dirname(p)) and not p.startswith(("/usr/", "/dev/")):
                if not (shared(p) and shared(os.path.realpath(p))):
                    return p
    return None


def clean_env():
    """The job's settings go along; this machine's session, the caller's Python and anything that looks like a secret do not."""
    drop = re.compile(r"TOKEN|SECRET|PASSW|CREDENTIAL|API_?KEY|_KEY$|^(HERMES|_HERMES|BWS|SSH|DBUS|XDG|WAYLAND|LD|VIRTUAL_ENV|CONDA|SYSTEMD|GIT)(_|$)"
                      r"|^(DISPLAY|TMPDIR|PATH|HOME|PWD|OLDPWD|SHLVL|_|BLENDER|BLENDER_LOCAL|BLENDER_HOST)$|^BASH_FUNC", re.I)
    return {k: v for k, v in os.environ.items() if not drop.search(k)}


def user_folder():
    """Blender's settings and add-ons for this job: the folder, and which parts of it are Blender's (a caller may keep
    its own files in there too: tools/surface_glb.py)."""
    d = os.environ.get("BLENDER_USER_RESOURCES")
    if not d:
        v = re.search(r"blender-(\d+\.\d+)", BLENDER)
        d = HOME + "/.config/blender/" + v.group(1) if v else ""
        return (d, ["."]) if os.path.isdir(d) else ("", [])
    parts = [x for x in ("config", "extensions", "scripts", "datafiles") if d and os.path.isdir(d + "/" + x)]
    return (d if parts else ""), parts


def away(where, args, ask=False):
    """Runs the job on the other machine. Returns ("rc", code), ("no", reason) or ("lost", reason)."""
    user, userdirs = user_folder()
    job = {"user": user, "userdirs": userdirs, "args": args, "env": clean_env(), "cwd": os.getcwd(), "blender": BLENDER, "shared": SHARED, "ask": ask, "silence": SILENCE,
           "slots": int(os.environ.get("AWAY_SLOTS", "5")), "back": socket.gethostname().split(".")[0]}
    far = FAR.encode()
    boot = "import sys;n=int(sys.stdin.buffer.readline());exec(compile(sys.stdin.buffer.read(n),'away','exec'))"
    p = subprocess.Popen(["ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "ServerAliveInterval=5", "-o", "ServerAliveCountMax=4",
                          "-o", "ControlPath=none", where, 'exec /usr/bin/python3 -c "%s"' % boot],
                         stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    # stopped from outside (timeout, Ctrl-C): closing the pipe is what stops the job there
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, lambda n, f: (p.kill(), os._exit(128 + n)))
    state = {"started": False, "end": None, "ssh": ""}

    def errors():
        blank = b""
        for line in p.stderr:
            text = line.decode("utf-8", "replace").rstrip("\r\n")
            if text.startswith(MARK):
                blank = b""      # the empty line before a mark is the far side's
                what = text[len(MARK):]
                if what == "start":
                    state["started"] = True
                    log("running on %s" % where)
                else:
                    state["end"] = what
                continue
            sys.stderr.buffer.write(blank)
            blank = b""
            if not state["started"]:
                state["ssh"] = text
            elif not text:
                blank = line
            else:
                sys.stderr.buffer.write(line)
            sys.stderr.buffer.flush()
        sys.stderr.buffer.write(blank)
        sys.stderr.buffer.flush()

    t = threading.Thread(target=errors, daemon=True)
    t.start()
    try:
        p.stdin.write(b"%d\n" % len(far) + far + json.dumps(job).encode() + b"\n")
        p.stdin.flush()
        while True:
            try:
                p.wait(BEAT)
                break
            except subprocess.TimeoutExpired:
                p.stdin.write(b"\n")
                p.stdin.flush()
    except BrokenPipeError:
        p.wait()
    try:
        p.stdin.close()
    except BrokenPipeError:   # it never took the job
        pass
    t.join(5)
    end = state["end"] or ""
    word, _, rest = end.partition(" ")
    if word == "rc":
        return "rc", int(rest)
    if word in ("no", "yes"):
        return word, rest
    if word == "yield":
        return "yield", rest
    if not state["started"]:
        return "no", "%s does not answer (%s)" % (where, state["ssh"] or "ssh exit %s" % p.returncode)
    return "lost", "lost the connection to %s" % where


def main():
    args = sys.argv[1:]
    where = host()
    if args == ["--away-status"]:
        if not where:
            print("no other machine named: every job runs here")
            return
        word, why = away(where, [], ask=True)
        print("%s: %s" % (where, "free, jobs go there" if word == "yes" else "jobs run here, " + why))
        return
    if not where:
        here(args)
    hidden = not_visible(args)
    if hidden:
        log("running here: %s cannot be seen from %s" % (hidden, where))
        here(args)
    word, what = away(where, args)
    if word == "rc":
        sys.exit(what)
    if word == "lost":
        # the far side notices the silence and stops the job: only then is it safe to write the same files from here
        log("%s, starting again here in %d s" % (what, SILENCE + 5))
        time.sleep(SILENCE + 5)
    else:
        log("%s: %s" % ("stopped there and starting again here" if word == "yield" else "running here", what))
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(s, signal.SIG_DFL)
    here(args)


if __name__ == "__main__":
    main()
