# Windows AE installer (source preview)

**Status: source preview, not a tested Windows installer.** The development
machine is a Mac, so the `.aex` has not been compiled or loaded in Windows AE,
and CUDA inference has not been run. Build and validate on Windows before
sharing this with end users.

Inspired by the architecture of
[US3B3/CorridorKey-2.0-Premiere-Plugin](https://github.com/US3B3/CorridorKey-2.0-Premiere-Plugin)
(same Corridor Key Licence 2.0): a pinned official CorridorKey 2.0 checkout, a
private venv with CUDA PyTorch, official weight downloads, and a local
loopback-only helper. Unlike that Premiere UXP panel, this package installs
our **native SmartFX effect** and the **same float32 HTTP worker protocol**
used by the verified Mac AE/Nuke plug-ins (port 9765), with the backend
switched from Apple MPS to CUDA.

## What the installer does

1. Checks Python 3.12, an NVIDIA RTX GPU and free disk space (~15 GB).
2. Installs git if needed (winget), clones the pinned CorridorKey 2.0 commit,
   creates a venv, installs CUDA PyTorch (cu128) and the official requirements,
   and downloads the official model weights (~5 GB).
3. Installs the shared worker and a `Start CorridorKey Worker.bat` launcher in
   `%LOCALAPPDATA%\CorridorKey2-AE`, and copies `CorridorKey 2.aex` into the
   user-level `MediaCore` plug-ins folder (a system-wide alternative path is
   printed for cases where AE ignores the user folder).
4. Adds nothing to Windows startup and does not compile the `.aex` itself.

## Files

- `Install CorridorKey 2 AE.bat` — finds Python 3.12 and runs `install_ae.py`.
- `install_ae.py` — idempotent installer, logs to
  `%LOCALAPPDATA%\CorridorKey2-AE\install.log`.
- `worker/corridorkey_worker.py` — copied from the repository's shared worker
  (Windows selects the CUDA backend automatically).
- `payload/CorridorKey 2.aex` — **you must build this on Windows first** (see
  `native/ae/win/README.md`). The installer stops with a clear error if it is
  missing instead of pretending to succeed.

## Usage after installing

Restart After Effects, apply **Keying → CorridorKey 2**, choose the matching
**Working RGB**, and start `Start CorridorKey Worker.bat` before rendering.
The worker binds `127.0.0.1:9765` only.
