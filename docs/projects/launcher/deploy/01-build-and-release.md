---
layout: DocLayout
sidebar: false
title: '构建与发版'
tagline: '从源码构建客户端与打包工具、发版脚本、版本目录隔离与回滚验证'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

launcher 仓库包含三个构建单元：完整客户端（src-core + src-windui，在 workspace 内）、精简版 lite（lite，workspace 内第三个成员）与打包工具（src-pkgtool，被 workspace 排除）。发版经统一 Python 脚本同步版本号、构建并把产物复制到 `dist/<版本号>/`。本篇面向维护者，把构建命令、发版参数、版本隔离与回滚验证写全。

## 核心特性

- workspace 统一依赖解析：src-core、src-windui 与 lite 共享根 Cargo.lock，一条 `cargo build` 覆盖三个 crate。
- src-pkgtool 自带独立 Cargo.lock 与宽松 release profile（规避 windows-sys 编译崩溃）。
- `src-windui` 以本地路径依赖引用 wind-ui-rust，需按 Cargo.toml 注释把 fork 的 `feat/tray-set-visible` 分支 clone 到声明路径。
- 版本目录隔离：每个版本装进 `app_<version>` 独立目录，旧目录保留作回滚资产。

## 使用场景

- **本地开发**：`cargo run -p launcherclient-windui` 跑完整客户端、`--preview --stage 0-17` 看状态屏；`cargo run -p lite` 跑精简版、`--demo` 看六态弹窗。
- **打客户端发版包**：统一脚本同步版本号 + 烘焙产品线参数 + 构建 + 复制到 dist。
- **打 lite 精简包**：`npm run lite:release` / `lite:release:service`，产物输出到 `dist/<版本>/lite/` 或 `lite-service/`。
- **打打包工具**：单独构建 src-pkgtool。
- **回滚**：新版本出问题时切回旧版本目录。

## 快速上手

### 前置条件

| 项 | 要求 | 说明 |
| --- | --- | --- |
| 系统 | Windows x64 | windui 基于 Win32 / DirectWrite |
| Rust 工具链 | edition 2024，`rust-version = 1.99.1` | 根 Cargo.toml 声明 |
| windui 依赖 | fork 的 `feat/tray-set-visible` 分支 clone 到 `src-windui/Cargo.toml` 注释声明的路径 | 托盘显隐 API 只在 fork 分支上 |
| Python | 用统一发版脚本时需要 | `scripts/build.py` |

### 构建客户端

```powershell
# 构建整个 workspace（core + 客户端）
cargo build --release

# 只构建 / 运行完整客户端
cargo build -p launcherclient-windui --release
cargo run -p launcherclient-windui

# 只构建 / 运行 lite 精简版
cargo build -p lite --release
cargo run -p lite

# 测试（纯逻辑，无系统副作用）
cargo test -p qsltd-updater-core
cargo test -p qsltd-updater-core --features integration   # 真实服务冒烟，需管理员权限
```

### 构建打包工具

```powershell
cd src-pkgtool
cargo build --release          # 用本 crate 自己的宽松 release profile
```

### 打包 lite 精简版

```powershell
npm run lite:build:dry                 # 先预览最终配置与产物路径，不落盘
npm run lite:release                   # 无服务精简包 → dist/<版本>/lite/
npm run lite:release:service           # 带服务包 → dist/<版本>/lite-service/
```

lite 由 `scripts/build_lite.py` 打包，参数优先级为 CLI > `QSLTD_*` 环境变量 > `lite/config/update.json` 模板；默认固定 `services: []`、`required_libs_enabled: false`、`fail_open: true`。详见[lite 精简版下载器](/projects/launcher/guide/03-lite.html)。

### 发版脚本

```powershell
python scripts/build.py --target launcher
python scripts/build.py --target pkgtool
```

脚本统一同步版本号并构建，产物复制到 `dist/<版本号>/`。`package.json` 的 `qsm:release` 预设展示了完整发版参数（应用名、清单镜像、重试次数、服务名等）：

```powershell
python scripts/build.py --target launcher --name "聚合音乐" --app-name qsm `
  --manifest-url https://qsc.cdn.qcsm.ltd/update/qsm/version_2.json `
  --manifest-url https://qsw.us.ci/update/qsm/version.json `
  --homepage https://qsm.us.ci --retry-times 5 --max-versions 3 --service QsmServer
```

### 验证

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 编译通过 | `cargo build --release` | 无错误；`target/release/launcherclient.exe` 生成 |
| 逻辑测试 | `cargo test -p qsltd-updater-core` | 全绿 |
| 状态屏 | `target\release\launcherclient.exe --preview --stage F` | 各阶段界面正常渲染 |
| 无窗口检测 | `launcherclient.exe --check-only` | 按退出码 0/1/2/3 分支（见[命令行契约](/projects/launcher/reference/02-cli-and-manifest.html)） |
| 发版产物 | 查看 `dist/<版本号>/` | exe 与配置文件齐全、版本号正确 |

## 版本隔离与回滚

- 每个版本安装到 `%APPDATA%\<app_name>\app\app_<version>` 独立目录。
- 当前版本目录永不被清理；`max_versions`（默认 2，含当前版本）决定保留几份旧目录。
- 旧版本目录即回滚资产：新版本出问题时可直接切回旧目录（把 `app.json` 指回旧版本或重装旧包）。
- 启动时顺带清理上次删除失败的残留。

## 发版的产物配对清单

发版前逐项核对，任何一项缺失都会让客户端走不同失败分支：

| 产物 | 构建方 | 配对要求 |
| --- | --- | --- |
| `launcherclient.exe` | workspace 内 `cargo build --release` | 与清单的 `url` 版本对应 |
| `version.json` | pkgtool | `version` 与程序实际版本一致；`sha256` 与包一致 |
| 分卷 zip `.001`... | pkgtool | 文件名与清单 `parts[]` 完全一致 |
| `update.json`（随程序分发） | 人工维护 | `manifest_url` 指向正确 CDN 前缀 |
| 多镜像 `version_N.json` | pkgtool | 与 `manifest_url` 数组顺序一一对应 |

## 版本隔离与回滚的目录机制

磁盘布局（`%APPDATA%\<app_name>\`）：

```text
<app_name>/
  app.json                 当前版本号（客户端消费）
  app/
    app_2.1.2/             当前安装（从清单版本解压）
    app_2.1.1/             旧版本（保留供回滚）
    app_2.1.0/             更旧（超过 max_versions 会被清理）
  downloads/               分卷缓存（断点续传用）
  logs/updater.log         诊断日志
```

- 每次安装写新目录 `app_<version>`，不动旧目录——所以回滚只需改 `app.json` 指回旧版本目录
- `max_versions` 控制保留几代；清理在启动成功**之后**执行，避免回滚时无旧版可用
- `app.json` 是版本探测的真源（`--current-version` 可覆盖它做强制场景测试）

回滚步骤：停目标程序 → 改 `app.json` 的 version 为旧版 → 从 `app\app_<旧版本>\` 启动 → 确认无误后再清理新版本目录。若旧目录已被 `max_versions` 清掉，只能重新分发旧包。

## 更新器自身的更新

launcherclient 作为"更新别人的工具"，自身更新是个特殊场景：通常由宿主程序（如 qsm 壳）在启动时调同目录 `launcherclient.exe --check-only`，有更新则走更新流程替换自身二进制，并用 `QSLTD_FROM_UPDATER` 标记防止重启后循环检测。见证 qsm 的两阶段更新时序。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>本地编译报找不到 windui？</h4>
    <p><code>windui</code> 是绑定本机盘符的路径依赖，托盘显隐 API 只在 fork 的 <code>feat/tray-set-visible</code> 分支上（official 仓库无此 API）。换机时先按 <code>src-windui/Cargo.toml</code> 注释把该分支 clone 到声明路径，或把 path 依赖改成 git 依赖。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 pkgtool 不能进 workspace？</h4>
    <p>workspace 的 <code>[profile.release]</code> 全局唯一、成员无法覆盖；pkgtool 需要宽松设置规避 windows-sys 编译崩溃，所以被 exclude、自带 Cargo.lock。</p>
  </div>
  <div class="faq-item">
    <h4>强制更新如何生效？</h4>
    <p>由服务端清单 <code>min_version</code> / <code>force_update</code> 驱动，命中后界面阻断，只能更新或退出，用于安全补丁推送。</p>
  </div>
</div>
