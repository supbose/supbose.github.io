---
layout: DocLayout
sidebar: false
title: '后端独立部署'
tagline: '源码运行、单文件 exe、NSSM 服务三种形态与 Linux 部署'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇讲 musicdl-server 的三种运行形态：源码直接跑、PyInstaller 单文件 exe、NSSM 包装为 Windows 服务，以及 Linux 源码部署。后端默认监听 `127.0.0.1:52341`，无认证；安全前提见[安全与限制](/projects/qsm/reference/04-security-and-limits.html)。接口见[HTTP 接口参考](/projects/qsm/reference/01-api.html)。

## 核心特性

- **源码运行**：`py -3.14 src-modular/app.py`，依赖装在 Python 3.14 上（用 Windows py launcher 锁版本）。
- **单文件 exe**：`build.py` 用 PyInstaller 产出 `qsm-server.exe`（+ `.sha256`），onefile 冷启动首次解压可达数秒。
- **Windows 服务**：NSSM 包装为 `QsmMusicDlServer`（SYSTEM、开机自启、崩溃重启延迟 5s、stdout 日志重定向）。
- **Linux 部署**：源码运行，数据目录 `~/.qsm`（详见后端仓库《Linux启动服务.md》）。
- **版本注入**：`SERVER_VERSION = 1.1.6`，由 `build.py` 打包时从仓库根 `package.json` 注入校验。

## 使用场景

- **随桌面客户端分发**：`qsm-server.exe` 与 `qsm.exe` 同目录，壳自动拉起。
- **独立常驻服务**：NSSM 注册 `QsmMusicDlServer`，不装桌面端也能用。
- **本机程序复用**：直接调 REST/SSE API，无需认证。
- **Linux 机器**：源码运行，用 systemd 或启动脚本常驻。

## 快速上手

### 前置条件

| 形态 | 要求 | 说明 |
| --- | --- | --- |
| 源码运行 | Python 3.14 + `requirements.txt` 依赖 | 用 `py -3.14` 锁版本 |
| 单文件 exe | PyInstaller（经 `build.py`） | 产物 `qsm-server.exe` + `.sha256` |
| Windows 服务 | NSSM + 管理员权限 | `nssm.exe`、`qsm-server.exe`、`install.bat` 放同目录 |
| 通用 | 端口 `127.0.0.1:52341` 空闲、目标为 git 仓库非必需 | 无认证，仅回环是安全边界 |

### 源码运行（后端仓库根目录）

```bash
# 装依赖（Python 3.14）
py -3.14 -m pip install -r requirements.txt

# 起服务（默认 127.0.0.1:52341；BACKEND_PORT 可改端口）
py -3.14 src-modular/app.py

# 验证
curl http://127.0.0.1:52341/api/health
curl http://127.0.0.1:52341/api/settings
```

pnpm/npm 封装脚本：`pnpm dev:modular`（源码起服务）、`pnpm dev:check`（健康检查）、`pnpm logs`（跟踪 `%ProgramData%\qsm\logs\server.log`）。

### 构建单文件 exe

```bash
py -3.14 src-modular/build.py                # PyInstaller 编译 → dist/qsm-server.exe + .sha256
py -3.14 src-modular/build.py --check-only   # 只自检（入口/语法/导入/7 个运行时依赖）
py -3.14 src-modular/build.py --dry-run      # 只打印编译命令
py -3.14 src-modular/build.py --smoke        # 打包后拉起 exe 冒烟打 /api/health + /api/sources
```

### 注册 Windows 服务

管理员终端，把 `nssm.exe`、`qsm-server.exe` 与 `install.bat` 放同目录：`install.bat` 一键完成清理旧服务 → nssm install → 工作目录/日志重定向/UTF-8 环境 → 开机自启 + 崩溃重启延迟 5s → 启动。卸载用 `uninstall.bat`；管理命令 `nssm status|start|stop|restart QsmMusicDlServer`。

验证：`nssm status QsmMusicDlServer` 显示 SERVICE_RUNNING，`curl /api/health` 返回 ok。

## 配置

| 项 | 默认值 | 说明 |
| --- | --- | --- |
| 监听 | `127.0.0.1:52341` | `BACKEND_PORT` 可覆盖 |
| 数据目录 | `%ProgramData%\qsm\` | `QSM_DATA_DIR` 可指定独立目录；Linux 为 `~/.qsm` |
| 服务名 | `QsmMusicDlServer` | 壳默认管理 `QsmServer`，复用需设 `QSM_SERVER_SERVICE_NAME` |
| 时区/编码 | — | NSSM 固化 `PYTHONIOENCODING=utf-8`、`PYTHONUTF8=1` |

完整变量见[配置项](/projects/qsm/reference/02-configuration.html)。

## 三种形态的选型决策

| 维度 | 源码运行 | 单文件 exe | NSSM 服务 |
| --- | --- | --- | --- |
| 适合 | 开发调试、改代码 | 随桌面端分发、临时常驻 | 生产常驻、开机自启 |
| 启动 | `py -3.14 app.py` | 双击/命令行拉起 | `nssm start QsmMusicDlServer` |
| 账户 | 当前用户 | 当前用户 | SYSTEM |
| 数据目录 | `%ProgramData%\qsm\` | 同左 | 同左（**不能**用 home） |
| 日志 | stdout | stdout | 重定向到文件 |
| 崩溃恢复 | 无 | 无 | 延迟 5s 自动重启 |
| 冷启动 | 快 | onefile 解压数秒 | 同 exe |

**SYSTEM 账户的坑**：`Path.home()` 在 SYSTEM 下解析到 System32，所以数据目录固定 `%ProgramData%\qsm`，默认下载目录也不能由服务端推算——必须由桌面壳算出用户目录后经 `/api/settings` 下发。这是"独立部署时下载目录要手动设"的根因。

## NSSM 服务的注册链条

`install.bat` 一键完成的事，展开看是这几步（明白顺序才能手工修复）：

```text
1. 清理旧服务   nssm stop/remove QsmMusicDlServer（忽略不存在）
2. nssm install QsmMusicDlServer <路径>\qsm-server.exe
3. 设置工作目录 ApplicationDirectory（相对路径依赖它）
4. 日志重定向   AppStdout / AppStderr → %ProgramData%\qsm\logs\
5. UTF-8 环境   PYTHONIOENCODING=utf-8、PYTHONUTF8=1
               ← 不设则 SYSTEM 下 stdout 是 GBK，日志中文全乱码
6. 开机自启     Start=SERVICE_AUTO_START
7. 崩溃恢复     AppRestartDelay=5000（5s）
8. nssm start → nssm status 应为 SERVICE_RUNNING
```

注意服务名 **不一致**：NSSM 注册的是 `QsmMusicDlServer`，桌面壳默认管理的是 `QsmServer`。想让壳接管已注册的服务，必须设 `QSM_SERVER_SERVICE_NAME=QsmMusicDlServer`——否则壳找不到服务，会走"直接拉起进程"兜底，可能出现双实例抢端口。

## 部署后的验证矩阵

| 检查 | 命令 | 期望 |
| --- | --- | --- |
| 进程活着 | `nssm status QsmMusicDlServer` / 任务管理器 | SERVICE_RUNNING |
| 健康 | `curl .../api/health` | `ok=true`、`api_version=2`、`sources_count>0` |
| 配置可读 | `curl .../api/settings` | 返回完整配置对象 |
| 端口绑定 | `netstat -ano \| findstr :52341` | `127.0.0.1`，**不是** `0.0.0.0` |
| 数据落点 | `dir "%ProgramData%\qsm\"` | `config.json`、`history.db`、`logs\` 已生成 |
| 编码正常 | 看 `logs\server.log` 中文 | 非 `??` 或替换符 |

::: danger 服务化更要守住回环
以 SYSTEM 常驻时端口若被对外放行，任何能访问该主机的人都能调全部接口（无认证）。Host/Origin 防护只挡浏览器，不挡外部直连。
:::

## 注意事项

::: danger 安全前提
无认证 + 仅回环是安全边界。注册服务或部署在服务器上时，确认端口未对外放行；Host/Origin 防护挡不住外部转发。
:::

- **SYSTEM 服务下 `Path.home()` 不可用**：数据目录固定 `%ProgramData%\qsm`，默认下载目录须由桌面端计算后下发。
- **冷启动慢**：onefile 首次解压可达数秒，客户端就绪等待默认 20s，冒烟测试轮询上限 120s。
- **代理只认 `QSM_PROXY`**：启动期清空系统代理并置 `NO_PROXY=*`。
- 升级与数据备份见[升级、备份与回滚](/projects/qsm/deploy/03-upgrade-rollback.html)。
