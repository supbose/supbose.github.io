---
layout: DocLayout
sidebar: false
title: '构建与测试'
tagline: 'npm / Cargo / PyInstaller 构建命令、验证清单、后端单测'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇汇总两个仓库的构建与验证命令。桌面端用 npm 脚本编排前端（Vite）与 Rust 壳（Tauri/Cargo）；后端用 `py -3.14` 直接跑源码或用 `build.py`（PyInstaller）打单文件 exe。架构背景见[架构与请求链路](/projects/qsm/dev/01-architecture.html)。

## 核心特性

### 桌面端构建脚本（仓库根 `package.json`）

| 命令 | 作用 |
| --- | --- |
| `npm run build` | 前端构建 → `frontend/dist` |
| `npm run build:tauri` | 正式打包：自动 clean-dist + 前端构建，再 `cargo tauri build` |
| `npm run check:tauri` | `cargo check`（Rust 壳快速校验） |
| `npm run test:tauri` | `cargo test` |
| `npm run dev:tauri` | 桌面开发：清 5173 占用 → `cargo tauri dev`（含单实例检测提示） |
| `npm run dev:vite` | 仅前端开发（Vite 5173，`/api` 代理到后端） |
| `npm run clean:dist` | `node scripts/clean-dist.js` 清理前端产物 |

### 后端构建脚本（仓库根 `package.json` 封装 `py -3.14`）

| 命令 | 作用 |
| --- | --- |
| `pnpm dev:modular` / `pnpm dev` | 源码起服务 |
| `pnpm dev:check` | 健康检查 `curl /api/health` |
| `pnpm build:modular` | PyInstaller 编译 → `dist/qsm-server.exe` |
| `pnpm build:modular:check` | 只自检（入口/语法/导入/7 个运行时依赖） |
| `pnpm build:modular:dry` | 只打印编译命令 |
| `pnpm build:modular:smoke` | 打包后拉起 exe 冒烟打 health + sources |
| `pnpm verify:modular` | `verify_parity.py --auto`（模块化版与旧单文件接口逐字等价比对） |
| `pnpm update:python` | `pip install -r requirements.txt` |

## 使用场景

- **日常开发**：前端 `npm run dev:vite` + 后端 `pnpm dev:modular` 分开跑，改前端不用重启后端。
- **完整联调**：`npm run dev:tauri`（会检测并阻止已有生产实例）。
- **发版前自检**：桌面 `check:tauri` + `test:tauri`，后端 `build:modular:check` + `smoke` + `verify:modular`。

## 快速上手

```bash
# —— 桌面端仓库 ——
npm install
npm run check:tauri          # Rust 壳快速校验（快，先跑这个）
npm run test:tauri           # cargo test
npm run build                # 前端构建
npm run build:tauri          # 正式打包

# —— 后端仓库 ——
py -3.14 -m pip install -r requirements.txt
pnpm verify:modular          # 接口等价守护
pnpm build:modular:check     # 构建自检
pnpm build:modular:smoke     # 打包后冒烟
```

验证：构建脚本无报错；后端冒烟 `/api/health`、`/api/sources` 正常返回；`verify:modular` 通过。

## 配置

- 桌面 Rust 工具链 ≥ 1.77.2（`Cargo.toml` 的 `rust-version`）；Tauri 2 CLI 需 `cargo install tauri-cli`。
- 后端锁 Python 3.14（Windows py launcher），依赖来自 `requirements.txt`（musicdl 走 pip 发行包 ≥2.14.2）。
- 安装包用 Inno Setup 6.7.3（`inno-build/Main.iss`），见[桌面端安装与发版](/projects/qsm/deploy/01-desktop-install.html)。

## 四条验证管线与各自职责

四个"验证"命令看着像，实则守不同东西，发版前都应跑：

| 命令 | 验证什么 | 失败意味着 | 耗时 |
| --- | --- | --- | --- |
| `npm run check:tauri` | Rust 壳 `cargo check` 编译通过 | 类型/借用错误 | 快 |
| `npm run test:tauri` | Rust 单元测试 | 壳逻辑回归 | 中 |
| `pnpm build:modular:check` | 后端入口/语法/导入/7 个运行时依赖 | 打包产物会缺依赖 | 快 |
| `pnpm verify:modular` | 模块化版与旧单文件接口**逐字等价** | 重构改坏了契约 | 中 |

另有 `pnpm build:modular:smoke`：真正打包出 `qsm-server.exe` 后拉起，打 `/api/health` 与 `/api/sources`——验证的是"打包后能跑"，前几个验证不了这层。

## 构建产物落点

| 产物 | 生成命令 | 位置 | 说明 |
| --- | --- | --- | --- |
| 前端静态资源 | `npm run build` | `frontend/dist/` | Vite 产物 |
| Rust 壳 exe | `cargo tauri build` | `src-tauri/target/release/` | GUI 子系统，无控制台 |
| 后端单文件 exe | `pnpm build:modular` | `dist/qsm-server.exe` | PyInstaller onefile |
| 安装包 | Inno Setup 6.7.3 | `inno-build/` 输出 | 装后四件套同目录 |

四件套同目录是启动前提：`qsm.exe` 按同级找 `qsm-server.exe`（`QSM_SERVER_EXE` 可覆盖）、ffmpeg 与 `launcherclient.exe`。少一个就走不同的失败分支——后端 exe 缺失停在"无法连接后端"，ffmpeg 缺失只在视频转码时报错。

## 版本一致性校验

`build.py` 会比对 `constants.SERVER_VERSION` 与根 `package.json` 的版本，不一致直接报错。这是防止"壳显示 v1.1.6、后端报 v1.1.5"这类难查的版本漂移。前端还有 `EXPECTED_API_VERSION` 与后端 `/api/health` 的 `api_version` 对齐断言——版本数字与契约版本是两回事，前者随发版变、后者只在接口结构不兼容时 +1。

::: tip 开发 iteration 的快路径
改前端只跑 `npm run dev:vite`（5173，`/api` 代理到后端），不用起 Tauri；改后端只跑 `pnpm dev:modular`。完整联调才用 `npm run dev:tauri`——它会检测并阻止已有生产实例（单实例机制）。
:::

## 注意事项

- **`dev:tauri` 前退出生产版 qsm**：单实例机制会让 dev 启动秒退，脚本已内置检测提示。
- **后端自检别跳**：`build.py` 会检查 7 个运行时依赖（含 pywidevine），缺失时打包产物不可用。
- **接口等价守护**：改后端接口后跑 `verify:modular`，确保模块化版与旧实现等价，避免悄悄破坏契约。
- **版本注入校验**：`build.py` 会比对 `constants.SERVER_VERSION` 与根 `package.json`，不一致直接报错。
- 构建/启动失败的排障见[故障排查](/projects/qsm/dev/03-troubleshooting.html)。
