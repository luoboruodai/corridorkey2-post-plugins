![CorridorKey 2 post-production plug-in collection](assets/banner.svg)

# CorridorKey 2 · Post-production Plug-in Collection

**[中文](README.md) | English**

[![Release](https://img.shields.io/badge/release-v0.1.0-2ea44f)](https://github.com/luoboruodai/corridorkey2-post-plugins/releases/latest)
[![macOS verified](https://img.shields.io/badge/macOS-arm64%20verified-2ea44f?logo=apple&logoColor=white)](https://github.com/luoboruodai/corridorkey2-post-plugins/releases/latest)
[![Windows source](https://img.shields.io/badge/Windows-source%20preview-d4a017)](native/ae/win/README.md)
[![Licence](https://img.shields.io/badge/licence-CC%20BY--NC--SA%204.0%20%2B%20terms-orange)](LICENSE)

**Unofficial native green-screen keying with CorridorKey 2**, for After Effects and Nuke. The model runs on **your own GPU** — no cloud host, SSH tunnel or paid inference service. Built from source, not a repackaged commercial plug-in. Weights are downloaded from the official publishers with SHA-256 verification; this repository contains no weights, host SDKs or test footage.

## The three deliverables

| Deliverable | Platform | Status | Get it |
|---|---|---|---|
| **AE one-click installer** | macOS arm64 (Apple Silicon) | ✅ Verified with the real model | [CorridorKey2-AE-macOS-arm64.zip](https://github.com/luoboruodai/corridorkey2-post-plugins/releases/latest) |
| **Nuke 17.1 one-click installer** | macOS arm64 | ✅ Native frame **and** Temporal Shot verified | [CorridorKey2-Nuke17.1-macOS-arm64.zip](https://github.com/luoboruodai/corridorkey2-post-plugins/releases/latest) |
| **Windows AE port** | Windows 10/11 + NVIDIA RTX | 🛠 **Source preview**: not compiled or tested on Windows | [Build notes](native/ae/win/README.md) · [Installer](installers/windows/README.md) |

## Quick start

### Mac · After Effects (verified)

1. Download and unzip `CorridorKey2-AE-macOS-arm64.zip` from [Releases](https://github.com/luoboruodai/corridorkey2-post-plugins/releases/latest).
2. Double-click **`Install CorridorKey 2 AE.command`** (right-click → Open if macOS blocks it). No sudo, git or uv needed; confirm to download the official model (~5 GB, resumable; `--no-model` installs only the plug-in side).
3. Save your work and **restart AE**, then apply **Keying → CorridorKey 2**. Set **Working RGB** to match the project: `Scene-linear sRGB / Rec.709` or `sRGB (encoded)`.
4. Start the local worker before rendering and leave it running:
   ```bash
   bash "$HOME/Library/Application Support/CorridorKey2-Mac-Plugins/start-worker.command"
   ```
   It binds `127.0.0.1:9765` only.

### Mac · Nuke 17.1 (verified)

1. Unzip `CorridorKey2-Nuke17.1-macOS-arm64.zip` and double-click **`Install CorridorKey 2 Nuke.command`**.
2. The installer backs up `~/.nuke/init.py` and writes an idempotent marked block (no duplicates on re-runs; an existing hand-written CorridorKey configuration is left untouched).
3. Restart Nuke 17.1 (matching licence required):
   - **Keyer → CorridorKey2 (Native Frame)** for the current frame.
   - **Keyer → CorridorKey2 (Temporal Shot - Mac)** for a whole shot, with optional first/every-frame hints and a Read + Switch result graph.
4. **24 GB Macs:** stop the single-frame worker before a Temporal Shot so two model copies are not resident. If CVT's memory guard trips while other apps hold compressed RAM, enable the node's compressed-RAM opt-in (off by default).

### Windows · After Effects (source preview, unverified)

[![windows-ae CI](https://github.com/luoboruodai/corridorkey2-post-plugins/actions/workflows/windows-ae.yml/badge.svg)](https://github.com/luoboruodai/corridorkey2-post-plugins/actions/workflows/windows-ae.yml)

> ⚠️ The development machine is a Mac. The `.aex` has **not been loaded in Windows AE**, and CUDA inference has not been run. The `windows-ae` GitHub Actions workflow compiles the `.aex` with MSVC on windows-2022, checks its exports and embedded PiPL, and runs the libcurl transport smoke test on Windows (see the `CorridorKey2-aex-windows-x64` artifact). Validate the host load and GPU inference on a real Windows workstation before distributing to end users.

The architecture follows [US3B3/CorridorKey-2.0-Premiere-Plugin](https://github.com/US3B3/CorridorKey-2.0-Premiere-Plugin) (same Corridor Key Licence 2.0): pinned official CorridorKey 2.0, CUDA PyTorch, official weights and a loopback-only helper. Instead of a Premiere UXP panel, this package installs our **native SmartFX effect** and reuses the **same float32 HTTP worker protocol** as the verified Mac plug-ins (port 9765), with the backend switched from Apple MPS to CUDA.

1. Build the `.aex` with MSVC on Windows: see [native/ae/win/README.md](native/ae/win/README.md).
2. Run `installers/windows/Install CorridorKey 2 AE.bat` to install the Python environment, CUDA PyTorch, official weights, worker and effect: see [installers/windows/README.md](installers/windows/README.md).

## Measured results

On an **Apple M5 Pro (24 GB unified memory)**, Python 3.12.14 / PyTorch 2.15.0 (bf16), with the same 960×540 green-screen photo:

| Check | Result |
|---|---|
| Official model and dependencies | All **34 files** in CVT's manifest passed SHA-256 verification |
| AE binary ↔ Nuke native node | Alpha mean `0.187136` vs `0.186995`; alpha MAE `0.000704`, premultiplied RGB MAE `0.000493`; strictly premultiplied, no NaNs |
| Warm single-frame time | ~**3.49 s** (AE), ~**3.4–3.9 s** (Nuke) |
| Temporal Shot ↔ native node | Alpha MAE `0.000131`, correlation `0.999998`; exported Read + Switch **bit-identical** to the Group output; earlier cache generations preserved |
| AE callback tests | All six 8/16/32-bpc × linear/encoded-sRGB combinations, offset origins, padded rows, cancellation and missing-worker handling |
| One-click installers | **25 + 8 sandbox checks passed**; the zip-installed worker completed real-model inference |

## Verification boundaries (read this)

- **No automated render inside the AE GUI yet:** the user's AE project was open and was not modified, and AE's `-noui` / Render Engine does not run scripts without an `.aep`. What is verified is the **installed AE binary driving the real model through its SmartFX entry points**; a quick visual check in an AE comp is still recommended.
- **Windows is uncompiled and untested:** the PiPL generator matches the Mac Rez payload **byte for byte**, and the macOS C++ build and worker regressions pass, but the MSVC build, `.aex` loading and CUDA inference need a Windows + NVIDIA machine.
- Synthetic callback/transport tests are not evidence of model quality, and a compile, signature or health endpoint is not a successful key.

## Build from source

```bash
# Prepare the pinned reference (see native/nuke/README.md and installers/README.md)
git clone https://github.com/creativevideotips/cvt-corridorkey2.git .local/cvt-corridorkey2
git -C .local/cvt-corridorkey2 checkout 9ac2b8c2928f9259b3b71851ce965cba3e798638

# Official model + private Python environment (~5 GB, licence prompt and checksums preserved)
bash tools/setup-model.command

# Build the plug-ins (host SDKs required)
AE_SDK_ROOT=/path/to/ae-sdk native/ae/build.sh
NUKE_SDK=/path/to/Nuke17.1v2.app native/nuke/build.sh

# Assemble the two Mac installer zips into dist/installers/ (with SHA256SUMS)
installers/build-packages.sh
```

Layout: `native/ae` (SmartFX + Windows port), `native/nuke` (NDK node + shot workflow), `worker` (shared local worker; MPS on macOS, CUDA on Windows), `tools` (model setup / worker launcher), `installers` (Mac and Windows installers and packaging).

## Licence and credits

Released under the **Corridor Key Licence 2.0** (CC BY-NC-SA 4.0 with additional terms — see [LICENSE](LICENSE)): the code must stay freely accessible, keep the CorridorKey name and the same licence; resale/repackaging and paid inference services are restricted; commercial integration and organisations above the revenue threshold need official seats. Model weights and their foundation models keep their own licences.

- [CorridorKey 2.0](https://github.com/nikopueringer/CorridorKey2.0) (`485f5e9`) — model and official runtime, by Zachary Harris with Niko Pueringer / Corridor Digital.
- [CVT CorridorKey 2](https://github.com/creativevideotips/cvt-corridorkey2) (`9ac2b8c`) — Apple MPS adapter and shot worker, by Chadwick / Creative Video Tips.
- [CorridorKey 2.0 Nuke reference](https://github.com/gireshahid33/CorridorKey2.0-Nuke) (`6bb58b1`) — shot-node interaction and Read + Switch workflow.
- [US3B3 Premiere Plugin](https://github.com/US3B3/CorridorKey-2.0-Premiere-Plugin) — architecture reference for the Windows install chain and CUDA backend.

**Unofficial project**, not endorsed by Corridor Digital, Adobe or Foundry. The official supported product is at [corridorkey.com](https://corridorkey.com).
