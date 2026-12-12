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

## 版本兼容的决策规则

升级前先判断"要不要两端一起升"，规则只看 `api_version`：

| 情况 | `api_version` | 处理 |
| --- | --- | --- |
| 只改 UI / 修 bug / 加字段（兼容） | 不变 | 两端可独立升，version 不同也能配合 |
| 接口结构不兼容（删字段/改语义） | 后端 +1 | 旧前端断言失败 → **必须同步升前端** |
| 只升后端忘了升前端 | 后端已 +1 | 前端启动报契约不匹配，回退后端或升前端 |
| 只升前端（新前端要求更高契约） | 前端期望值 +1 | 后端断言不过，需先升后端 |

`version`（客户端 1.1.5 / 服务端 1.1.6）与 `musicdl_version` **只用于展示排查**，不要拿来判断兼容性——发版就变，与接口契约无关。

## 两阶段更新的完整时序

```text
旧版 qsm.exe 启动
   │
   ├─ 壳调同目录 launcherclient.exe 检测更新（QSLTD_UPDATER 可覆盖路径）
   │
   ├─ 命中新版本 → 更新器下载并替换二进制 → 拉回主程序
   │     └─ 置 QSLTD_FROM_UPDATER 标记
   │
   ├─ 重启 → 壳见标记 → 跳过更新检测（防"更新完又检测又更新"的循环）
   │
   └─ 清标记 → 恢复正常启动流程
```

更新器只替换二进制，**不碰数据目录**——这是"覆盖安装不丢配置/历史"的机制保障。若更新器未随包（`launcherclient.exe` 缺失），更新检测不可用但主程序正常；此时走手动覆盖安装即可。

## 回滚的完整决策树

```text
升级后出问题
   │
   ├─ 只是 UI/操作不习惯 → 设里改回偏好（本机偏好可能已变，需重设）
   │
   ├─ 后端接口断言失败 → 大概率 api_version 不匹配
   │     ├─ 后端升了前端没升 → 回退 qsm-server.exe 或升前端
   │     └─ 前端升了后端没升 → 升后端
   │
   ├─ 数据异常（历史空/配置丢）→ 数据目录被动过
   │     ├─ 停服务/退客户端
   │     └─ 从备份还原 %ProgramData%\qsm\ 与 %LOCALAPPDATA%\qsm\
   │
   └─ 完全回退到旧版
         1. 停服务 / 退出客户端（避免文件占用）
         2. 还原旧 qsm.exe / qsm-server.exe
         3. 如数据也异常，还原两侧数据目录
         4. 启动验证：health 返回旧 version、状态点绿、历史可见
```

关键顺序：**先停机再还原**——运行时二进制与数据文件被占用，直接覆盖会不完整。回滚后必须验证历史记录可见，这是数据完整性的最小信号。

## 备份的最小集与完整集

| 集 | 内容 | 适用 |
| --- | --- | --- |
| 最小集 | `config.json`、`history.db`、`custom_sources\`、`backend-url.txt` | 快速升级前，保住配置/历史/自定义源/API 地址 |
| 完整集 | 上述 + `cache\` + `%LOCALAPPDATA%\qsm\` 全目录 + 下载目录 | 迁移机器、长期归档 |
| 可跳过 | `logs\`、`player-cache\`、`speedtest\` 临时文件 | 都能重建，不影响恢复 |

下载目录的文件**不在数据目录里**——若下载目录设在 `%USERPROFILE%\Downloads\qsm-download`，迁移机器时容易被漏掉，要单独拷。

## 注意事项

- **两端可独立升级，但契约要对齐**：只要 `api_version` 一致，version 不同也能配合；结构不兼容时后端 +1 会让旧前端断言失败，需同步升级前端。
- **数据目录不要随版本删**：升级只替换二进制，配置与历史在数据目录，覆盖安装不清。
- **冒烟验证别省**：后端升级后跑 `build.py --smoke`，确认 `/api/health`、`/api/sources` 正常。
- **回滚先停机**：还原前停服务/退出客户端，避免运行时文件被占用导致还原不完整。
- 构建命令见[构建与测试](/projects/qsm/dev/02-build-and-test.html)，升级后异常见[故障排查](/projects/qsm/dev/03-troubleshooting.html)。
