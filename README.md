![CorridorKey 2 后期插件集合](assets/banner.svg)

# CorridorKey 2 后期插件集合

**中文 | [English](README.en.md)**

[![Release](https://img.shields.io/badge/release-v0.1.0-2ea44f)](https://github.com/luoboruodai/corridorkey2-post-plugins/releases/latest)
[![macOS verified](https://img.shields.io/badge/macOS-arm64%20%E5%B7%B2%E5%AE%9E%E6%B5%8B-2ea44f?logo=apple&logoColor=white)](https://github.com/luoboruodai/corridorkey2-post-plugins/releases/latest)
[![Windows source](https://img.shields.io/badge/Windows-%E6%BA%90%E7%A0%81%E9%A2%84%E8%A7%88-d4a017)](native/ae/win/README.md)
[![Licence](https://img.shields.io/badge/licence-CC%20BY--NC--SA%204.0%20%2B%20terms-orange)](LICENSE)

非官方的 **CorridorKey 2 原生绿幕抠像插件集**：After Effects 与 Nuke 的原生插件，模型在**本机 GPU** 上运行，不需要云端、SSH 隧道或付费推理服务。源码构建，不是商业插件的二次打包；模型权重由官方渠道下载并做 SHA-256 校验，本仓库不含权重、宿主 SDK 或测试素材。

## 三个物料与当前状态

| 物料 | 平台 | 状态 | 获取 |
|---|---|---|---|
| **AE 一键安装包** | macOS arm64（Apple Silicon） | ✅ 真实模型实测通过 | [CorridorKey2-AE-macOS-arm64.zip](https://github.com/luoboruodai/corridorkey2-post-plugins/releases/latest) |
| **Nuke 17.1 一键安装包** | macOS arm64 | ✅ 单帧 + 整镜头真实实测通过 | [CorridorKey2-Nuke17.1-macOS-arm64.zip](https://github.com/luoboruodai/corridorkey2-post-plugins/releases/latest) |
| **AE Windows 移植** | Windows 10/11 + NVIDIA RTX | 🛠 **源码预览**：未在 Windows 编译或实测 | [构建说明](native/ae/win/README.md) · [安装器](installers/windows/README.md) |

## 快速开始

### Mac · After Effects（已实测）

1. 从 [Releases](https://github.com/luoboruodai/corridorkey2-post-plugins/releases/latest) 下载并解压 `CorridorKey2-AE-macOS-arm64.zip`。
2. 双击 **`Install CorridorKey 2 AE.command`**（如被拦截，右键 → 打开）。免 sudo、免装 git/uv；确认后开始下载官方模型（约 5 GB，可断点续传；加 `--no-model` 可只装插件）。
3. 保存工作并**重启 AE**，添加 **Keying → CorridorKey 2**，将 **Working RGB** 选为与工程一致（线性工程选 `Scene-linear sRGB / Rec.709`，普通 sRGB 工程选 `sRGB (encoded)`）。
4. 渲染前启动本机 worker（保持运行）：
   ```bash
   bash "$HOME/Library/Application Support/CorridorKey2-Mac-Plugins/start-worker.command"
   ```
   仅监听 `127.0.0.1:9765`，不对外联网。

### Mac · Nuke 17.1（已实测）

1. 解压 `CorridorKey2-Nuke17.1-macOS-arm64.zip`，双击 **`Install CorridorKey 2 Nuke.command`**。
2. 安装器会备份 `~/.nuke/init.py` 后写入幂等配置块（重复安装不重复追加；检测到旧版手工配置则不擅自改动）。
3. 重启 Nuke 17.1（需要匹配版本的许可）：
   - **Keyer → CorridorKey2 (Native Frame)**：当前帧抠像。
   - **Keyer → CorridorKey2 (Temporal Shot - Mac)**：整镜头时序抠像，支持首帧/逐帧提示蒙版、Read + Switch 结果导出。
4. **24 GB 内存提示**：跑整镜头前先停掉单帧 worker，避免两份模型同时驻留；若其他应用占用压缩内存导致 CVT 误报内存不足，可勾选节点上的压缩内存开关（默认关闭）。

### Windows · After Effects（源码预览，未实测）

[![windows-ae CI](https://github.com/luoboruodai/corridorkey2-post-plugins/actions/workflows/windows-ae.yml/badge.svg)](https://github.com/luoboruodai/corridorkey2-post-plugins/actions/workflows/windows-ae.yml)

> ⚠️ 开发机是 Mac，`.aex` **尚未在 Windows AE 中加载验证**，CUDA 推理也未实测。GitHub Actions 的 `windows-ae` workflow 会在 windows-2022 上用 MSVC 编译 `.aex`、检查导出符号与内嵌 PiPL，并在 Windows 上运行 libcurl 传输冒烟测试（产物见 Actions 的 `CorridorKey2-aex-windows-x64` artifact）。请在真实 Windows 工作站上完成宿主与 GPU 验证后再分发给最终用户。

架构借鉴 [US3B3/CorridorKey-2.0-Premiere-Plugin](https://github.com/US3B3/CorridorKey-2.0-Premiere-Plugin)（同一 Corridor Key Licence 2.0）：固定版本的官方 CorridorKey 2.0 + CUDA PyTorch + 官方权重 + 本机回环 worker；与之不同的是，本包安装的是我们的**原生 SmartFX 效果**，并复用与 Mac 版相同的 float32 HTTP worker 协议（端口 9765，后端由 Apple MPS 换成 CUDA）。

1. 在 Windows 上用 MSVC 构建 `.aex`：见 [native/ae/win/README.md](native/ae/win/README.md)。
2. 双击 `installers/windows/Install CorridorKey 2 AE.bat`：自动安装 Python 环境、CUDA PyTorch、官方权重、worker 与插件，详见 [installers/windows/README.md](installers/windows/README.md)。

## 真实验证数据

在 **Apple M5 Pro（24 GB 统一内存）**、Python 3.12.14 / PyTorch 2.15.0（bf16）上，使用同一张 960×540 真实绿幕照片：

| 验证项 | 结果 |
|---|---|
| 官方模型与依赖 | CVT 清单全部 **34 个文件 SHA-256 校验通过** |
| AE 插件二进制 ↔ Nuke 原生节点 | Alpha 均值 `0.187136` vs `0.186995`；Alpha MAE `0.000704`、预乘 RGB MAE `0.000493`；严格预乘、无 NaN |
| 热态单帧耗时 | AE 约 **3.49 秒**；Nuke 约 **3.4–3.9 秒** |
| Nuke 整镜头 ↔ 原生节点 | Alpha MAE `0.000131`，相关性 `0.999998`；导出的 Read + Switch 与 Group 输出**逐位一致**，历史缓存未删改 |
| AE 插件回调测试 | 8/16/32 bpc × 线性/编码 sRGB 六种组合、非零原点、行填充、取消、缺 worker 处理全部通过 |
| 一键安装包 | 沙盒 HOME 端到端 **25 + 8 项检查通过**；zip 安装的 worker 真实模型推理通过 |

## 验证边界（务必阅读）

- **AE 界面内的合成渲染尚未自动执行**：测试时用户的 AE 工程处于打开状态，未新建或改动它；AE 的 `-noui` / Render Engine 在没有 `.aep` 工程时不会执行脚本。已验证的是**已安装 AE 插件二进制经 SmartFX 接口直连真实模型**，建议在 AE 合成里再做一次目视确认。
- **Windows 版未编译、未实测**：PiPL 生成器已在本机与 Mac Rez 产物**逐字节一致**，Mac 端 C++ 与 worker 回归通过，但 MSVC 编译、`.aex` 加载、CUDA 推理都需要 Windows + NVIDIA 环境验证。
- 回调/传输等合成测试不构成模型质量证据；编译、签名、健康检查也不等于抠像成功。

## 从源码构建与打包

```bash
# 准备固定版本的上游参考（详见 native/nuke/README.md 与 installers/README.md）
git clone https://github.com/creativevideotips/cvt-corridorkey2.git .local/cvt-corridorkey2
git -C .local/cvt-corridorkey2 checkout 9ac2b8c2928f9259b3b71851ce965cba3e798638

# 安装官方模型与独立 Python 环境（约 5 GB 权重，保留许可提示与校验）
bash tools/setup-model.command

# 构建插件（需要对应宿主 SDK）
AE_SDK_ROOT=/path/to/ae-sdk native/ae/build.sh
NUKE_SDK=/path/to/Nuke17.1v2.app native/nuke/build.sh

# 生成两个 Mac 一键安装包到 dist/installers/（含 SHA256SUMS）
installers/build-packages.sh
```

目录：`native/ae`（AE SmartFX 与 Windows 移植）、`native/nuke`（NDK 节点与整镜头工作流）、`worker`（共享本机 worker，macOS 走 MPS、Windows 走 CUDA）、`tools`（模型安装/worker 启动）、`installers`（Mac/Windows 安装器与打包脚本）。

## 许可与致谢

本项目使用 **Corridor Key Licence 2.0**（CC BY-NC-SA 4.0 附加条款，见 [LICENSE](LICENSE)）：必须保持免费可获取、保留 CorridorKey 名称与同一许可；转售/重新打包和付费推理服务受限制；商业软件集成与超过收入阈值的组织需要官方许可。模型权重与其基础模型保留各自许可。

- [CorridorKey 2.0](https://github.com/nikopueringer/CorridorKey2.0)（`485f5e9`）：模型与官方 runtime，原作者 Zachary Harris 与 Niko Pueringer / Corridor Digital。
- [CVT CorridorKey 2](https://github.com/creativevideotips/cvt-corridorkey2)（`9ac2b8c`）：Apple MPS 适配与整镜头 worker，Chadwick / Creative Video Tips。
- [CorridorKey 2.0 Nuke 参考](https://github.com/gireshahid33/CorridorKey2.0-Nuke)（`6bb58b1`）：Nuke 整镜头交互与 Read + Switch 工作流。
- [US3B3 Premiere Plugin](https://github.com/US3B3/CorridorKey-2.0-Premiere-Plugin)：Windows 自动安装链路与 CUDA 后端的架构借鉴。

**非官方项目**，未获 Corridor Digital、Adobe 或 Foundry 认可。官方支持的产品请见 [corridorkey.com](https://corridorkey.com)。
