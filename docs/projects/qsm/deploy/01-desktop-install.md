---
layout: DocLayout
sidebar: false
title: '桌面端安装与发版'
tagline: 'Inno Setup 安装包、WebView2 检测、版本真源与发版产物'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇讲桌面客户端的安装包制作与发版口径。QSM 正式分发走 **Inno Setup** 安装包（不是 Tauri 自带打包），产物把 `qsm.exe`、后端 `qsm-server.exe`、ffmpeg、更新器放在同一目录。后端可独立部署见[后端独立部署](/projects/qsm/deploy/02-backend-deploy.html)。

## 核心特性

- **Inno Setup 打包**：安装包模板在桌面端仓库 `inno-build/Main.iss`，通用 Inno Setup 6.7.3 模板，默认 x64。
- **WebView2 开关**：`EnableWebView2Check` 控制 WebView2 检测/打包——开启时安装期检测，缺失可打包引导。
- **Tauri 自带打包已停用**：`src-tauri/tauri.conf.json` 中 `bundle.active` 为 false，NSIS/MSI 直打包不再使用。
- **版本真源分离**：发布版本号唯一真源是根 `package.json` 的 `version`（当前 1.1.5）；`tauri.conf.json` / `Cargo.toml` 是独立的内部编号。
- **更新器交接**：同目录 `launcherclient.exe`（launcher 项目产物）做两阶段更新检测与交接，详见[升级、备份与回滚](/projects/qsm/deploy/03-upgrade-rollback.html)。

## 使用场景

- **给最终用户安装**：运行安装包，装完双击 `qsm.exe` 即用。
- **定制安装包**：改 `inno-build/Main.iss` 的开关（如 WebView2 检测、安装目录）。
- **发版**：更新根 `package.json` 版本 → 构建 → 打安装包。

## 快速上手

```bash
# 桌面端仓库根目录：正式打包（自动先 clean-dist + 前端构建，再 cargo tauri build）
npm run build:tauri

# 只构建前端（产物 frontend/dist）
npm run build

# 用 Inno Setup 编译安装包（需本机装 Inno Setup 6.7.3）
# 打开 inno-build/Main.iss 编译，产出安装包 exe
```

产物清单：`qsm.exe`、`qsm-server.exe`（来自后端仓库构建）、`ffmpeg/`、`launcherclient.exe`、前端 `dist` 资源。

验证：安装后启动，状态点变绿，搜索可用。

## 配置

| 项 | 值 | 说明 |
| --- | --- | --- |
| 安装包模板 | `inno-build/Main.iss` | Inno Setup 6.7.3，默认 x64 |
| `EnableWebView2Check` | 开关 | 控制 WebView2 检测/打包 |
| `bundle.active` | false | Tauri 自带打包停用 |
| 版本真源 | 根 `package.json` | 当前 1.1.5 |

## 安装包的产物拼装

正式安装包不是 Tauri 直出，而是 Inno Setup 把四个独立构建的产物拼进同一目录——理解拼装关系才能定位"少一个文件"的失败：

| 产物 | 来自 | 构建命令 | 缺失后果 |
| --- | --- | --- | --- |
| `qsm.exe` | 桌面端 Rust 壳 | `npm run build:tauri` | 无主程序 |
| `frontend/dist/` | 桌面端 Vue 前端 | `npm run build`（build:tauri 自动带） | 白屏 |
| `qsm-server.exe` | 后端仓库 PyInstaller | `py -3.14 src-modular/build.py` | 停在"无法连接后端" |
| `ffmpeg/` | 随包拷贝 | 构建流程 | 仅视频转码时报错；播放 H.264 不受影响 |
| `launcherclient.exe` | launcher 项目产物 | 独立构建 | 更新检测不可用，主程序仍可用 |

`src-tauri/tauri.conf.json` 的 `bundle.active=false`——Tauri 自带的 NSIS/MSI 打包已停用，只用它产出 exe，安装包交给 Inno Setup（`inno-build/Main.iss`，6.7.3，默认 x64）。

## WebView2 的处理

`EnableWebView2Check` 开关控制安装期行为：

- **开启**：安装时检测 WebView2 Runtime，缺失可打引导包/提示安装
- Windows 10/11 多数已预装 WebView2，但精简版/LTSC 可能没有——这类机器上不开检测会直接白屏（表现和 `frontend/dist` 缺失一样，排障时两者都要查）

## 版本号的三套编号

| 编号 | 真源 | 用途 | 能否当兼容判断 |
| --- | --- | --- | --- |
| 发布版本 `1.1.5` | 根 `package.json` | 用户看到的版本、发版口径 | 否 |
| 服务端版本 `SERVER_VERSION` | `constants.py`（build.py 注入校验） | 排查"跑的是哪版后端" | 否 |
| 内部编号 | `tauri.conf.json` / `Cargo.toml` | 构建系统内部 | 否 |
| 接口契约 `api_version=2` | `/api/health` | **唯一**兼容性判断依据 | 是 |

`build.py` 打包时会比对 `constants.SERVER_VERSION` 与 `package.json`，不一致直接报错——防止"壳显示新版、后端报旧版"的漂移。

## 注意事项

- **版本别改错地方**：发版只改根 `package.json`，不要只改 `tauri.conf.json` 或 `Cargo.toml`（它们是内部编号）。
- **后端 exe 需先构建**：`qsm-server.exe` 由后端仓库的 `build.py` 产出，打包前确认版本配套（契约 `api_version=2`）。
- **release 无控制台**：GUI 子系统，启动失败只进日志，排障见[故障排查](/projects/qsm/dev/03-troubleshooting.html)。
- 构建命令细节见[构建与测试](/projects/qsm/dev/02-build-and-test.html)。
