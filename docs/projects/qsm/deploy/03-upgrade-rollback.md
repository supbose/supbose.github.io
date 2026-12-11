---
layout: DocLayout
sidebar: false
title: '升级、备份与回滚'
tagline: '更新器两阶段流程、版本协商、备份清单与回滚验证'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇讲 QSM 的升级机制与数据保护。桌面端通过同目录 `launcherclient.exe`（launcher 项目产物）做两阶段更新检测与交接；客户端与后端版本号独立维护，靠 `/api/health` 的 `api_version` 协商契约兼容。数据布局见[数据模型与文件布局](/projects/qsm/reference/03-data-model.html)。

## 核心特性

- **两阶段更新**：启动期由壳调用同目录更新器检测，命中后更新器拉回并置 `QSLTD_FROM_UPDATER` 标记，重启后跳过检测防循环。
- **版本协商**：`api_version = 2`，前端断言同值；仅结构不兼容时 +1。`version`（客户端 1.1.5）与 `version`（服务端 1.1.6）独立维护，只用于展示排查。
- **版本真源**：客户端看根 `package.json`，服务端看 `src-modular/qsm_server/constants.py` 的 `SERVER_VERSION`（构建时由 `build.py` 注入校验）。
- **数据可迁移**：配置、历史、缓存、自定义源集中在 `%ProgramData%\qsm\`，壳偏好在 `%LOCALAPPDATA%\qsm\`，备份/回滚按目录整包操作。

## 使用场景

- **用户升级客户端**：新安装包覆盖安装，或在设置里触发更新器。
- **单独升级后端**：替换 `qsm-server.exe`（注意版本配套）。
- **迁移机器/重装**：备份数据目录 → 新机安装 → 还原。
- **升级失败回滚**：还原旧版本二进制 + 数据目录。

## 快速上手

### 备份清单

```bash
# 服务端业务数据（配置、历史、缓存、自定义源、日志）
# Windows：整目录复制 %ProgramData%\qsm\
# 壳侧偏好与播放器缓存：整目录复制 %LOCALAPPDATA%\qsm\
```

升级前至少备份：`config.json`（配置）、`history.db`（下载历史）、`custom_sources\`（自定义音源）、`backend-url.txt`（API 地址）。联机部署另存当前 `api_version` 与两端版本号。

### 升级路径

```text
1. 客户端：安装新版本安装包（覆盖安装，数据目录不动）
2. 后端：替换 qsm-server.exe，或重新构建 + 重启服务
   py -3.14 src-modular/build.py --smoke   # 打包后冒烟验证
3. 验证：curl /api/health 看 version / api_version，启动客户端看状态点
```

### 回滚验证

```text
1. 停服务/退出客户端 → 还原旧版二进制（qsm.exe / qsm-server.exe）
2. 如需还原数据：把备份的 %ProgramData%\qsm\ 与 %LOCALAPPDATA%\qsm\ 拷回
3. 启动验证：/api/health 返回旧版 version，客户端状态点变绿，历史记录可见
```

## 配置

| 项 | 当前值 | 说明 |
| --- | --- | --- |
| 客户端版本 | 1.1.5 | 根 `package.json` |
| 服务端版本 | 1.1.6 | `constants.SERVER_VERSION` |
| 接口契约 | `api_version=2` | 前端断言同值，不兼容才 +1 |
| 更新器 | `launcherclient.exe` | 同目录，`QSLTD_UPDATER` 可覆盖路径 |

## 注意事项

- **两端可独立升级，但契约要对齐**：只要 `api_version` 一致，version 不同也能配合；结构不兼容时后端 +1 会让旧前端断言失败，需同步升级前端。
- **数据目录不要随版本删**：升级只替换二进制，配置与历史在数据目录，覆盖安装不清。
- **冒烟验证别省**：后端升级后跑 `build.py --smoke`，确认 `/api/health`、`/api/sources` 正常。
- **回滚先停机**：还原前停服务/退出客户端，避免运行时文件被占用导致还原不完整。
- 构建命令见[构建与测试](/projects/qsm/dev/02-build-and-test.html)，升级后异常见[故障排查](/projects/qsm/dev/03-troubleshooting.html)。
