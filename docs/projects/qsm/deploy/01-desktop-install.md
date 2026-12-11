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

## 注意事项

- **版本别改错地方**：发版只改根 `package.json`，不要只改 `tauri.conf.json` 或 `Cargo.toml`（它们是内部编号）。
- **后端 exe 需先构建**：`qsm-server.exe` 由后端仓库的 `build.py` 产出，打包前确认版本配套（契约 `api_version=2`）。
- **release 无控制台**：GUI 子系统，启动失败只进日志，排障见[故障排查](/projects/qsm/dev/03-troubleshooting.html)。
- 构建命令细节见[构建与测试](/projects/qsm/dev/02-build-and-test.html)。
