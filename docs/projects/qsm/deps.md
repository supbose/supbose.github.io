---
layout: DocLayout
sidebar: false
title: '第三方依赖'
tagline: '聚合音乐各构建单元的第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本页汇总聚合音乐两个构建单元（桌面客户端 `frontend/` + `src-tauri/`、后端服务 `musicdl-server/src-modular/`）的第三方依赖。版本口径：Node 依赖取自 `frontend/package.json` 与 `package-lock.json`（括号内为声明范围），Rust 依赖取自 `src-tauri/Cargo.toml` 与 `Cargo.lock`，Python 依赖取自 `requirements.txt`（声明范围 + 本机 Python 3.14 实装版本）；协议列为 SPDX 标识，双许可写 `MIT OR Apache-2.0`。

## 桌面客户端（frontend + src-tauri）

#### 前端依赖（`frontend/package.json`）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| vue | 3.5.43（^3.5.0） | MIT | 前端框架（SPA 主界面 + 独立播放器窗口） |
| vue-router | 4.6.4（^4.5.0） | MIT | hash 路由（tauri:// 协议下无刷新问题） |
| pinia | 2.3.1（^2.3.0） | MIT | 状态管理（search / player / download / transcode / sources 等 store） |
| axios | 1.20.0（^1.7.0） | MIT | REST 请求客户端（baseURL 由壳下发） |
| @tauri-apps/api | 2.12.1（^2.12.1） | MIT OR Apache-2.0 | WebView 侧调用壳命令（invoke）与窗口控制 |
| @tauri-apps/plugin-dialog | 2.8.1（^2.8.1） | MIT OR Apache-2.0 | 目录选择对话框（设置页挑下载目录） |
| vite（dev） | 6.4.3（^6.0.0） | MIT | 构建工具，双入口 `index.html` / `player.html` |
| @vitejs/plugin-vue（dev） | 5.2.4（^5.2.0） | MIT | Vite 的 Vue SFC 编译插件 |
| @esbuild/win32-x64（optional） | 0.25.12（^0.25.0） | MIT | Windows x64 平台可选二进制 |

#### Rust 依赖（`src-tauri/Cargo.toml`）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| tauri（protocol-asset、tray-icon） | 2.12.1（2） | MIT OR Apache-2.0 | 桌面壳框架；asset 协议直读本机媒体文件、系统托盘 |
| tauri-plugin-single-instance | 2.5.2（2） | MIT OR Apache-2.0 | 单实例：二次启动聚焦已有窗口 |
| tauri-plugin-dialog | 2.8.1（2） | MIT OR Apache-2.0 | 目录选择对话框（刻意只开这一个，不引入 fs 插件） |
| serde（derive） | 1.0.229（1） | MIT OR Apache-2.0 | IPC 数据结构序列化 |
| serde_json | 1.0.151（1） | MIT OR Apache-2.0 | 健康检查 JSON 解析、版本号读取 |
| runas | 1.2.0（1） | Apache-2.0 | 非管理员时经 UAC 提权重启自身跑 `install-service` 子命令 |
| encoding_rs | 0.8.42（0.8） | (MIT OR Apache-2.0) AND BSD-3-Clause | GBK 解码：后端 PyInstaller 产物在 Windows 可能按 cp936 输出日志 |
| tauri-build（build） | 2.7.1（2） | MIT OR Apache-2.0 | 构建脚本 |
| indexmap（build，std） | 1.9.3（1.9） | MIT OR Apache-2.0 | 依赖树 workaround：修复 schemars 0.8.22 未开启 indexmap `std` 导致的 E0107，上游修复后可移除 |

关键传递依赖：tokio 1.53.2（异步运行时）、hyper 1.11.1、wry 0.57.0（WebView 抽象层）、webview2-com 0.39.1、tray-icon 0.25.1 + muda 0.20.0、schemars 0.8.22。

#### 本地/捆绑资源（非包管理器依赖）

| 资源 | 位置 | 用途 |
| --- | --- | --- |
| ffmpeg / ffprobe | `src-tauri/resources/ffmpeg/`（打包）、仓库根 `ffmpeg/`（开发） | 播放转码与编码探测；查找顺序 `QSM_FFMPEG` → 资源目录 → PATH |
| qsm-server.exe | 与 `qsm.exe` 同目录 | 后端 sidecar，由 musicdl-server 仓库构建产出，壳只负责拉起/监管 |
| launcherclient.exe | 与 `qsm.exe` 同目录 | 通用更新器（launcher 项目产物），两阶段检测/交接更新 |

## 后端服务（musicdl-server）

#### 直接依赖（`src-modular/requirements.txt`）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| flask | 3.1.3（>=3.0.0,<4） | BSD-3-Clause | Web 框架：蓝图路由、JSON 响应 |
| flask-cors | 4.0.2（>=4.0.0,<5） | MIT | CORS 响应头（与 guard_origin 共用白名单） |
| musicdl | 2.14.2（>=2.14.2） | PolyForm-Noncommercial-1.0.0 | 音乐源聚合引擎：60+ 平台检索/解析/下载 |
| waitress | 3.0.2（>=3.0.0） | ZPL-2.1 | 生产 WSGI 服务器（threads=32，替代 app.run） |
| pywin32 | 312（>=306，仅 Windows） | BSD-3-Clause | 打开资源管理器、Session 0 交互等 Windows API |
| imageio-ffmpeg | 0.6.0（>=0.5） | BSD-2-Clause | 自带静态 ffmpeg 二进制（转码执行体，PyInstaller 自动收录） |
| mutagen | 1.48.1（>=1.47） | GPL-2.0-or-later | 音频元数据 / 时长探测 |

注释掉的 pystray / Pillow 为早期托盘助手依赖，已停用。

#### 关键传递依赖（随 pip 安装）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| Werkzeug | 3.1.9 | BSD-3-Clause | Flask WSGI 工具层（响应流、文件下发） |
| Jinja2 / MarkupSafe | 3.1.6 / 3.0.3 | BSD-3-Clause | Flask 模板引擎依赖 |
| click / itsdangerous / blinker | 8.5.0 / 2.2.0 / 1.9.0 | BSD-3-Clause / BSD-3-Clause / MIT | Flask 运行时依赖 |
| requests | 2.34.2 | Apache-2.0 | musicdl 与联想词/仓库同步的 HTTP 客户端 |
| urllib3 / certifi / charset-normalizer / idna | 2.8.0 / 2026.7.22 / 3.5.2 / 3.20 | MIT / MPL-2.0 / MIT / BSD-3-Clause | requests 底层传输 |
| aigpy / curl-cffi / pywidevine / pymp4 等 | 随 musicdl | MIT / MIT / GPL-3.0-only / Apache-2.0 | musicdl 各源客户端与 DRM/解析支撑（build.py 自检的 7 个运行时依赖含 pywidevine） |
| nodejs-wheel | 24.19.0 | MIT（内置 Node.js 为 Apache-2.0） | musicdl 携带的 Node.js 发行包（洛雪 .js worker 仍按 PATH 上的 `node` 解析） |

#### 非 pip 外部依赖

| 依赖 | 用途 | 缺失时行为 |
| --- | --- | --- |
| Node.js（PATH 上的 `node`） | 运行洛雪 user_api .js 脚本（`customsources/lx_worker.js` 子进程 worker） | .js 源导入报明确提示，其余功能不受影响 |
| nssm.exe | 把 qsm-server.exe 包装为 Windows 服务（install.bat / 桌面端注册服务） | 服务路径跳过，退回纯进程模式 |
| PyInstaller | build.py 打包 `qsm-server.exe`（app.spec，collect_submodules 收录 qsm_server） | 仅构建期需要，build.py 可自动安装 |

## 注意事项

::: warning 协议合规
musicdl 为 PolyForm-Noncommercial-1.0.0（仅限非商业用途）；imageio-ffmpeg 自身 BSD-2-Clause，但随包静态 ffmpeg 二进制（gyan.dev essentials build，`--enable-gpl --enable-version3`）为 GPL-3.0-or-later；mutagen 为 GPL-2.0-or-later。商用分发前需逐项评估。
:::

- 版本号真源分离：客户端以根 `package.json`（1.1.5）为准，服务端以 `src-modular/qsm_server/constants.py` 的 `SERVER_VERSION`（1.1.6）为准，构建时由 `build.py` 注入校验。
- 更多构建与打包内容见[构建与测试](/projects/qsm/dev/02-build-and-test.html)。
