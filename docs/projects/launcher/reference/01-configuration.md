---
layout: DocLayout
sidebar: false
title: '配置项'
tagline: 'update.json 全表、构建期默认值覆盖、优先级与数据目录布局'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

launcherclient 的配置随 exe 分发在**同目录**（其次查找当前工作目录），为 flat JSON，所有字段可省略、缺省回落内置默认。优先级：**命令行参数 > update.json > 内置默认值**。首次运行若不存在会自动生成带 `_说明` 字段的默认模板；exe 目录不可写时模板落到当前工作目录（「设置」按钮会打开真实存在的那份，而不是不可写的首选位置）。完整命令行参数见[命令行与清单契约](/projects/launcher/reference/02-cli-and-manifest.html)。

## 核心特性

- 配置文件位置：exe 同目录优先，其次当前工作目录；生成路径由 `GENERATED_CONFIG_PATH` 记录供界面打开。
- 所有字段可省略，逐项回落内置默认（见 `src-core/src/defaults.rs`）。
- 数组型 `manifest_url` 支持单地址字符串或多地址数组（按序 + 并发故障转移）。
- 取值有归一化规则：`retry_times` 0 按 1、上限 10；并发 1~8；解压上限有范围与相互约束。

## 配置项一览

| 配置项 | 默认值 | 允许范围 / 归一化 | 说明 |
| --- | --- | --- | --- |
| `app_name` | `qsm` | 字符串 | 应用名，决定下载 / 安装 / 日志目录（`%APPDATA%\<app_name>`） |
| `manifest_url` | 内置两个地址 | 字符串或数组 | 更新清单地址；并发请求取最先成功者 |
| `name` | 「启动器」 | 去空白；空串视为未配置 | 窗口标题栏显示名，留空用编译期烘焙标题 |
| `launch` | 自动定位 | 字符串 | 更新完成后拉起的目标程序，相对路径按安装目录解析 |
| `current_version` | 自动探测 | 字符串 | 强制指定当前版本（备用，一般从本地 app.json 读） |
| `fail_open` | `false` | bool | 检查失败时是否静默拉起本地已装程序（仅本地安装有效时生效） |
| `homepage` | 内置默认 | URL | 全部地址失败后「前往官网」按钮的链接 |
| `retry_times` | `3` | 0→1，上限 10 | 同一环节自动重试次数（含首次） |
| `parts_concurrency` | `3` | 1~8 | 分卷并发下载数；CDN 单连接限速时调大，服务端限连接时调小 |
| `require_sha256` | `true` | bool | 是否强制要求清单提供校验值；显式 false 才放行缺校验包 |
| `required_libs_enabled` | `true` | bool | 必要库补齐总开关，关闭后清单下发也不检测不安装、不弹界面 |
| `launcher_template` | 自动判定 | F / H（大小写不敏感） | 界面模板；非法值回落 F。缺省时无参直启 F、带参调用 H |
| `max_extract_total_mb` | `8192` | 64~1048576 | 解压产物总量上限（防 zip bomb），超范围回落默认 |
| `max_extract_entry_mb` | `512` | 1~65536 | 单文件解压上限，不得超过总量上限 |
| `max_versions` | `2` | usize，0 用默认 | 保留的版本目录数（含当前版本，旧目录即回滚资产） |
| `services` | 不处理 | 字符串数组 | 更新前需停止并卸载的 Windows 服务名列表；卸载后不恢复不重启 |

完整示例：

```json
{
  "app_name": "qsm",
  "manifest_url": [
    "https://cdn.example.com/update/qsm/version_2.json",
    "https://origin.example.com/update/qsm/version.json"
  ],
  "fail_open": true,
  "homepage": "https://qsm.us.ci",
  "launch": "qsm.exe",
  "retry_times": 5,
  "parts_concurrency": 3,
  "require_sha256": true,
  "required_libs_enabled": true,
  "max_versions": 3,
  "services": ["QsmServer"]
}
```

## 配置

### 构建期默认值覆盖

`src-core/build.rs` 在编译期读取 `QSLTD_*` 环境变量把产品线参数**烘焙进 exe**，未传的项回落代码内置默认：

| 环境变量 | 对应配置 |
| --- | --- |
| `QSLTD_APP_NAME` | `app_name` |
| `QSLTD_NAME` | `name`（标题） |
| `QSLTD_MANIFEST_URLS` | `manifest_url` |
| `QSLTD_HOMEPAGE` | `homepage` |
| `QSLTD_LAUNCHER_TEMPLATE` | `launcher_template` |
| `QSLTD_RETRY_TIMES` | `retry_times` |
| `QSLTD_MAX_VERSIONS` | `max_versions` |
| `QSLTD_SERVICES` | `services` |

推荐经统一脚本传入，避免手工拼环境变量：

```powershell
python scripts/build.py --target launcher --app-name qsm `
  --manifest-url https://qsw.us.ci/update/qsm/version.json `
  --template F --retry-times 5 --max-versions 3 --service QsmServer
```

优先级链完整形态：**命令行参数 > update.json > 编译期烘焙默认 > 代码内置默认**。

### 数据目录

运行数据集中在平台配置目录（Windows 为 `%APPDATA%\<app_name>`，不可用时依次退到 `%LOCALAPPDATA%`、`%PROGRAMDATA%\QsLtdService`、当前目录）：

<div class="info-grid">
  <div class="info-item"><div class="label">app.json</div><div class="value">本地版本记录（UTC 秒级时间戳）；损坏或安装目录不存在时按 0.0.0 触发首次安装</div></div>
  <div class="info-item"><div class="label">app\app_&lt;版本&gt;</div><div class="value">各版本独立安装目录，旧目录作为回滚资产保留</div></div>
  <div class="info-item"><div class="label">downloads\</div><div class="value">下载缓存（完整包与分卷目录），安装成功后自动清理</div></div>
  <div class="info-item"><div class="label">logs\updater.log</div><div class="value">诊断日志，release GUI 进程唯一的事后追溯通道，轮转保留</div></div>
</div>

## 配置优先级的完整链条

源码 `config.rs` 明确的优先级：**命令行 > update.json > 内置默认值**。但不同字段的"回落链"不同，容易踩坑：

| 字段 | 优先级链 | 特殊规则 |
| --- | --- | --- |
| `manifest_url` | CLI `--manifest` > update.json > 内置默认 | 支持单字符串或多地址数组（`OneOrMany`），多地址按序故障转移 |
| `app_name` | CLI `--app-name` > update.json > 内置 `qsm` | 决定配置/下载/安装目录**和拉取的清单路径** |
| `name`（标题） | CLI `--name` > update.json > 编译期烘焙 | 有归一规则；最长 64 字符 |
| `template` | CLI `--template` > update.json > 自动判定 | F / H 模板，大小写不敏感 |
| `current_version` | CLI `--current-version` > 本地 app.json 探测 | 强制指定时跳过探测 |
| `require_sha256` | 默认 true；update.json 可设 false；CLI `--allow-missing-sha256` 只能再放宽 | **只能关校验不能开** |
| `parts_concurrency` | update.json > 默认 3 | CDN 单连接限速时调大明显提速 |
| `max_versions` | update.json > `defaults::BUILD_MAX_VERSIONS`（编译期烘焙） | 旧版本目录清理上限 |
| `retry_times` | update.json > 默认值 | 0 或 1 都视为只试一次 |

`update.json` 全部字段可选，未配置回退 `defaults.rs`。多地址 `manifest_url` 的故障转移：客户端并发短超时探测，取最先成功返回的清单；"切换镜像源"把选中地址提到首位、其余保留兜底。

## 资源上限的钳制逻辑

`resolve_extract_limits(total, entry)` 对解压总量与单文件大小做钳制，防止恶意清单打爆磁盘：

- 缺省用 `DEFAULT_EXTRACT_TOTAL_MB` / `DEFAULT_EXTRACT_ENTRY_MB`
- 传入值超过内置上限时**向下钳到上限**，不是报错
- 单文件上限不能超过总量上限（会被钳到总量值）

这是清单不可信前提下的最后一道防护——`--allow-missing-sha256` 放行缺校验值的包时，资源上限仍生效。

## 注意事项

::: warning 放行开关
`fail_open` 与 `require_sha256` 决定断网行为与校验强度；二者只在可信内网环境放行，公网环境保持默认。
:::

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 改了 update.json 没生效 | 是否在 exe 同目录、优先级是否被命令行覆盖 | 命令行 > update.json > 烘焙默认；用日志确认读取的配置路径 |
| 配置文件找不到 /「设置」打开空文件 | exe 目录是否可写 | 不可写时模板落到 cwd，界面打开的是 `GENERATED_CONFIG_PATH` 记录的那份 |
| 解压报超限 | 两个上限的取值范围与相互约束 | 单文件上限不得超过总量；超范围值回落默认，检查 `max_extract_*` |
