@echo off
setlocal EnableExtensions
rem Build the Windows CorridorKey 2.aex with MSVC + libcurl.
rem Run from "x64 Native Tools Command Prompt for VS 2022" (vcvars64 already loaded).
rem UNVERIFIED on this development machine (macOS): build on Windows before use.
if not defined VSCMD_ARG_TGT_ARCH (
  echo [CK2] Run this script from "x64 Native Tools Command Prompt for VS 2022".
  exit /b 1
)
if not defined AE_SDK_HEADERS set "AE_SDK_HEADERS=%~dp0..\..\..\.local\ae-sdk\Headers"
if not defined CURL_ROOT set "CURL_ROOT=%~dp0..\..\..\.local\curl-windows"
if not exist "%AE_SDK_HEADERS%\AE_Effect.h" (
  echo [CK2] Set AE_SDK_HEADERS to the After Effects SDK Headers directory.
  exit /b 1
)
if not exist "%CURL_ROOT%\include\curl\curl.h" (
  echo [CK2] Set CURL_ROOT to a static libcurl for Windows ^(include + lib^), e.g. vcpkg install curl:x64-windows-static
  exit /b 1
)
set "OUT_DIR=%~dp0..\..\..\dist\ae-win"
if not exist "%OUT_DIR%" mkdir "%OUT_DIR%"
py -3 "%~dp0make_pipl.py" --out "%~dp0CorridorKey2.pipl" || exit /b 1
rc.exe /nologo /fo"%~dp0CorridorKey2.res" "%~dp0CorridorKey2.rc" || exit /b 1
cl.exe /nologo /std:c++17 /O2 /MD /EHsc /c /I"%AE_SDK_HEADERS%" /I"%AE_SDK_HEADERS%\SP" /I"%CURL_ROOT%\include" /DAE_OS_WIN=1 /DCURL_STATICLIB /D_CRT_SECURE_NO_WARNINGS /DWIN32_LEAN_AND_MEAN /DNOMINMAX /Fo"%OUT_DIR%\" "%~dp0..\CorridorKey2.cpp" "%~dp0..\..\common\Keyer.cpp" || exit /b 1
link.exe /nologo /DLL /OUT:"%OUT_DIR%\CorridorKey 2.aex" "%OUT_DIR%\CorridorKey2.obj" "%OUT_DIR%\Keyer.obj" "%~dp0CorridorKey2.res" /LIBPATH:"%CURL_ROOT%\lib" libcurl.lib zlibstatic.lib ws2_32.lib wldap32.lib crypt32.lib advapi32.lib normaliz.lib || exit /b 1
echo [CK2] Built "%OUT_DIR%\CorridorKey 2.aex"
