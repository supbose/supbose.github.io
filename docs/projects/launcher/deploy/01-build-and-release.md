---
layout: DocLayout
sidebar: false
title: '构建与发版'
tagline: '从源码构建客户端与打包工具，版本目录隔离与回滚'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

launcher 仓库包含两个构建单元：客户端（src-core + src-windui，在 workspace 内）与打包工具（src-pkgtool，被 workspace 排除）。发版经统一 Python 脚本同步版本号、构建并把产物复制到 `dist/<版本号>/`。

## 核心特性

- workspace 统一依赖解析：src-core 与 src-windui 共享根 Cargo.lock，一条 `cargo build` 覆盖两个 crate
- src-pkgtool 自带独立 Cargo.lock 与宽松 release profile（规避 windows-sys 编译崩溃）
- `src-windui` 以本地路径依赖引用 wind-ui-rust，需按 Cargo.toml 注释把 fork 的 `feat/tray-set-visible` 分支 clone 到声明路径
- 版本目录隔离：每个版本装进 `app_<version>` 独立目录，旧目录保留作回滚资产

## 快速上手

### 构建客户端

要求 Windows x64、Rust 工具链（edition 2024，`rust-version = 1.99.1`）：

```powershell
# 构建整个 workspace（core + 客户端）
cargo build --release

# 只构建 / 运行客户端
cargo build -p launcherclient-windui --release
cargo run -p launcherclient-windui

# 测试（纯逻辑，无系统副作用）
cargo test -p qsltd-updater-core
cargo test -p qsltd-updater-core --features integration   # 真实服务冒烟，需管理员权限
```

### 发版脚本

```powershell
python scripts/build.py --target launcher
python scripts/build.py --target pkgtool
```

脚本统一同步版本号并构建，产物复制到 `dist/<版本号>/`。`qsm:release` 预设展示了完整发版参数（应用名、清单镜像、模板、重试次数、服务名等）。

## 版本隔离与回滚

- 每个版本安装到 `%APPDATA%\<app_name>\app\app_<version>` 独立目录
- 当前版本目录永不被清理；`max_versions`（默认 2，含当前版本）决定保留几份旧目录
- 旧版本目录即回滚资产：新版本出问题时可直接切回旧目录
- 启动时顺带清理上次删除失败的残留

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>本地编译报找不到 windui？</h4>
    <p><code>windui</code> 是绑定本机盘符的路径依赖，托盘显隐 API 只在 fork 的 <code>feat/tray-set-visible</code> 分支上（official 仓库无此 API）。换机时先按 <code>src-windui/Cargo.toml</code> 注释把该分支 clone 到声明路径，或把 path 依赖改成 git 依赖。</p>
  </div>
  <div class="faq-item">
    <h4>强制更新如何生效？</h4>
    <p>由服务端清单 <code>min_version</code> / <code>force_update</code> 驱动，命中后界面阻断，只能更新或退出，用于安全补丁推送。</p>
  </div>
</div>
