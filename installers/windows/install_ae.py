"""CorridorKey 2 AE (Windows) one-click installer, run by "Install CorridorKey 2 AE.bat".

Installs the official CorridorKey 2.0 runtime + CUDA PyTorch + model weights,
the shared float32 HTTP worker, a worker launcher, and the .aex effect.
Re-running is safe: finished steps are skipped or verified quickly.
Nothing is added to Windows startup (some antivirus tools flag that).

NOTE: the .aex must already exist in the package's payload folder (built with
native/ae/win/build-windows.bat on Windows). This installer does not compile it.
"""
import os
import shutil
import subprocess
import sys
import time
import urllib.request

SRC = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(os.environ["LOCALAPPDATA"], "CorridorKey2-AE")
CK_DIR = os.path.join(DEST, "CorridorKey2.0")
VENV = os.path.join(CK_DIR, "venv")
VPY = os.path.join(VENV, "Scripts", "python.exe")
CK_REPO = "https://github.com/nikopueringer/CorridorKey2.0"
CK_COMMIT = "485f5e9ab759ead6138cc990776184b59d6ea971"  # same pinned upstream as the Mac build
TORCH = ["torch==2.9.1", "torchvision==0.24.1", "--index-url", "https://download.pytorch.org/whl/cu128"]
NEED_GB = 15


class Fail(Exception):
    pass


class Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)
            st.flush()

    def flush(self):
        pass


def step(msg):
    print(f"\n==> {msg}")


def info(msg):
    print(f"    {msg}")


def run(what, cmd, cwd=None):
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding="utf-8", errors="replace")
    for line in p.stdout:
        sys.stdout.write(line)
    if p.wait() != 0:
        raise Fail(f"{what} failed (exit code {p.returncode}).")


def output(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError:
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def refresh_path():
    import winreg
    parts = []
    for root, key in ((winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
                      (winreg.HKEY_CURRENT_USER, "Environment")):
        try:
            with winreg.OpenKey(root, key) as k:
                parts.append(os.path.expandvars(winreg.QueryValueEx(k, "Path")[0]))
        except OSError:
            pass
    os.environ["PATH"] = ";".join(parts + [os.environ.get("PATH", "")])


def find_exe(name, *extra):
    found = shutil.which(name)
    if found:
        return found
    return next((p for p in extra if p and os.path.isfile(p)), None)


def worker_up():
    try:
        with urllib.request.urlopen("http://127.0.0.1:9765/health", timeout=2):
            return True
    except OSError:
        return False


def check_system():
    step("System check / 系统检查")
    smi = find_exe("nvidia-smi", r"C:\Windows\System32\nvidia-smi.exe")
    gpu = smi and output([smi, "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"])
    if not gpu:
        raise Fail("No NVIDIA GPU/driver found. The Windows worker needs an NVIDIA RTX GPU (30-series or newer).")
    info(f"GPU: {gpu.splitlines()[0]}")
    free_gb = shutil.disk_usage(DEST).free / 2**30
    if not os.path.isfile(os.path.join(CK_DIR, "weights", "corridorkey_v2.safetensors")) and free_gb < NEED_GB:
        raise Fail(f"Not enough disk space: {free_gb:.1f} GB free, at least {NEED_GB} GB required.")


def ensure_git():
    step("git")
    git = find_exe("git", os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), r"Git\cmd\git.exe"))
    if not git:
        info("Installing git via winget...")
        subprocess.run(["winget", "install", "-e", "--id", "Git.Git", "--silent",
                        "--accept-package-agreements", "--accept-source-agreements"])
        refresh_path()
        git = find_exe("git", os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), r"Git\cmd\git.exe"))
    if not git:
        raise Fail("Could not install git. Install it from https://git-scm.com and re-run this installer.")
    info(f"git: {git}")
    return git


def install_corridorkey(git):
    step("CorridorKey 2.0 source (pinned commit)")
    if not os.path.isdir(os.path.join(CK_DIR, ".git")):
        run("git clone", [git, "clone", "-q", CK_REPO, CK_DIR])
    if output([git, "-C", CK_DIR, "cat-file", "-e", CK_COMMIT + "^{commit}"]) is None:
        run("git fetch", [git, "-C", CK_DIR, "fetch", "-q", "origin"])
    run("git checkout", [git, "-C", CK_DIR, "-c", "advice.detachedHead=false", "checkout", "-q", CK_COMMIT])
    info(f"revision: {CK_COMMIT[:7]}")

    step("Python virtual environment")
    if os.path.isfile(VPY) and output([VPY, "-c", "import sys; print('%d.%d' % sys.version_info[:2])"]) != "3.12":
        info("Existing venv has a different Python version; recreating it.")
        shutil.rmtree(VENV)
    if not os.path.isfile(VPY):
        run("venv", [sys.executable, "-m", "venv", VENV])
    run("pip upgrade", [VPY, "-m", "pip", "install", "-q", "--upgrade", "pip"])

    step("PyTorch (CUDA) - about 3 GB on first install")
    run("torch install", [VPY, "-m", "pip", "install", *TORCH])

    step("CorridorKey requirements")
    run("requirements", [VPY, "-m", "pip", "install", "-r", os.path.join(CK_DIR, "requirements.txt"), "hf_xet"])

    step("Model weights - about 5 GB on first install")
    run("download weights", [VPY, os.path.join("scripts", "download_weights.py")], cwd=CK_DIR)

    step("CUDA check")
    run("CUDA check", [VPY, "-c", "import torch, sys; ok = torch.cuda.is_available(); "
                      "print('    CUDA:', ok, torch.cuda.get_device_name(0) if ok else ''); sys.exit(0 if ok else 1)"])


def install_worker_and_effect():
    step("Shared worker / 共享 worker")
    os.makedirs(os.path.join(DEST, "worker"), exist_ok=True)
    worker_src = next((p for p in (os.path.join(SRC, "worker", "corridorkey_worker.py"),
                                   os.path.join(SRC, "..", "..", "worker", "corridorkey_worker.py"))
                       if os.path.isfile(p)), None)
    if not worker_src:
        raise Fail("worker\\corridorkey_worker.py not found next to the installer or in the source tree.")
    shutil.copy2(worker_src, os.path.join(DEST, "worker", "corridorkey_worker.py"))
    launcher = os.path.join(DEST, "Start CorridorKey Worker.bat")
    with open(launcher, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("@echo off\r\n"
                "rem Local CorridorKey 2 worker (127.0.0.1:9765). Keep this window open while keying.\r\n"
                f'"{VPY}" "{os.path.join(DEST, "worker", "corridorkey_worker.py")}" --upstream "{CK_DIR}" --port 9765\r\n'
                "pause\r\n")
    info(f"Launcher: {launcher}")

    step("After Effects effect (.aex)")
    aex = next((p for p in (os.path.join(SRC, "payload", "CorridorKey 2.aex"),
                            os.path.join(SRC, "..", "..", "dist", "ae-win", "CorridorKey 2.aex"))
                if os.path.isfile(p)), None)
    if not aex:
        raise Fail("CorridorKey 2.aex is missing. Build it on Windows first with "
                   "native\\ae\\win\\build-windows.bat, then re-run this installer.")
    ae_dir = os.path.join(os.environ["APPDATA"], r"Adobe\Common\Plug-ins\7.0\MediaCore")
    os.makedirs(ae_dir, exist_ok=True)
    shutil.copy2(aex, os.path.join(ae_dir, "CorridorKey 2.aex"))
    info(f"Effect installed: {ae_dir}")
    info("If AE does not list it, copy the .aex to C:\\Program Files\\Adobe\\Common\\Plug-ins\\7.0\\MediaCore "
         "(administrator) instead.")


def main():
    os.makedirs(DEST, exist_ok=True)
    os.environ.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    log = open(os.path.join(DEST, "install.log"), "w", encoding="utf-8")
    sys.stdout = sys.stderr = Tee(sys.__stdout__, log)
    print("CorridorKey 2 AE installer (Windows) / CorridorKey 2 AE 安装器")
    print(f"Install folder: {DEST}")
    try:
        if sys.version_info[:2] != (3, 12):
            raise Fail(f"Python 3.12 is required, this is {sys.version.split()[0]}. Use the .bat launcher.")
        check_system()
        if worker_up():
            info("A worker is already running on 127.0.0.1:9765; close it before reinstalling if files are locked.")
        git = ensure_git()
        install_corridorkey(git)
        install_worker_and_effect()
    except Fail as e:
        print(f"\n[ERROR] {e}\nLog: {os.path.join(DEST, 'install.log')}")
        return 1
    print("\nInstall finished / 安装完成")
    print("1. Restart After Effects, apply Keying -> CorridorKey 2, set Working RGB to match the project.")
    print('2. Double-click "Start CorridorKey Worker.bat" before rendering (keep it running).')
    return 0


if __name__ == "__main__":
    sys.exit(main())
