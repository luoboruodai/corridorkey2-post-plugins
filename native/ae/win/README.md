# Windows AE build (source port, not yet built or tested on Windows)

This directory turns the macOS-verified SmartFX effect into a Windows `.aex`:

- `../CorridorKey2.cpp` is now platform-neutral: CoreServices is only included
  on Apple platforms and `CK_EXPORT` uses `__declspec(dllexport)` on Windows.
- `../../common/Keyer.cpp` already uses **libcurl**, which works on Windows
  unchanged (a static libcurl is linked).
- `make_pipl.py` generates the raw PiPL bytes for the resource compiler. It is
  **verified on the development Mac to match the macOS Rez payload byte for
  byte** (`--verify-rsrc`), so no Mac is needed for the Windows PiPL.
- `CorridorKey2.rc` embeds those bytes as resource type `PiPL`, ID 16000.
- `build-windows.bat` compiles and links `CorridorKey 2.aex` with MSVC.

## Requirements (on a Windows machine)

- Windows 10/11 x64, Visual Studio 2022 with the C++ workload.
- The After Effects SDK headers (`AE_SDK_HEADERS`; the same header set used for
  the Mac build works, since the SDK headers are platform-neutral).
- A static libcurl for Windows (`CURL_ROOT` with `include` and `lib`), e.g.
  `vcpkg install curl:x64-windows-static`.
- `py -3` (Python launcher) for the PiPL generator.

## Build

From **x64 Native Tools Command Prompt for VS 2022**:

```bat
set AE_SDK_HEADERS=C:\path\to\ae-sdk\Headers
set CURL_ROOT=C:\path\to\vcpkg\installed\x64-windows-static
native\ae\win\build-windows.bat
```

The result is `dist\ae-win\CorridorKey 2.aex`. Copy that file into the
installer package's `payload` folder and run the Windows installer in
`installers/windows`.

## Verification boundary

- **Verified on macOS:** the PiPL generator matches the Rez bytes exactly; the
  shared C++ still builds for macOS after the platform-neutral changes; the
  shared worker still passes real-model inference on macOS.
- **Not verified:** the MSVC compile, the `.rc` resource form, the `.aex`
  load inside Windows AE, and CUDA inference. These need a Windows machine
  with an NVIDIA RTX GPU. Do not describe this source port as a tested
  Windows installer.
