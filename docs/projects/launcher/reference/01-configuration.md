---
layout: DocLayout
sidebar: false
title: '配置项'
tagline: 'update.json 全表、构建期默认值覆盖与数据目录布局'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

launcherclient 的配置随 exe 分发在**同目录**（其次查找当前工作目录），为 flat JSON，所有字段可省略、缺省回落内置默认。优先级：**命令行参数 > update.json > 内置默认值**。首次运行若不存在会自动生成带 `_说明` 字段的默认模板。完整命令行参数见[命令行与清单契约](/projects/launcher/reference/02-cli-and-manifest.html)。

## 核心特性

- 配置文件位置：exe 同目录优先，其次当前工作目录
- 所有字段可省略，逐项回落内置默认
- 数组型 `manifest_url` 支持多镜像并发容灾

## 配置项一览

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `app_name` | `qsm` | 应用名，决定下载 / 安装 / 日志目录（`%APPDATA%\<app_name>`） |
| `manifest_url` | 内置两个地址 | 更新清单地址，单个字符串或数组；并发请求取最先成功者 |
| `name` | 「启动器」 | 窗口标题栏显示名，留空用编译期烘焙标题 |
| `launch` | 自动定位 | 更新完成后拉起的目标程序 |
| `current_version` | 自动探测 | 强制指定当前版本（备用，一般从本地 app.json 读） |
| `fail_open` | `false` | 检查失败时是否静默拉起本地已装程序（仅本地安装有效时生效） |
| `homepage` | 内置默认 | 全部地址失败后「前往官网」按钮的链接 |
| `retry_times` | `3` | 同一环节自动重试次数（含首次），0 按 1 处理，上限 10 |
| `parts_concurrency` | `3` | 分卷并发下载数，允许 1~8 |
| `require_sha256` | `true` | 是否强制要求清单提供校验值 |
| `required_libs_enabled` | `true` | 必要库补齐总开关，关闭后清单下发也不检测不安装 |
| `launcher_template` | 自动判定 | 界面模板 F / H，非法值回落 F |
| `max_extract_total_mb` | `8192` | 解压产物总量上限（防 zip bomb），允许 64~1048576 |
| `max_extract_entry_mb` | `512` | 单文件解压上限，允许 1~65536，不超总量 |
| `max_versions` | `2` | 保留的版本目录数（含当前版本，旧目录即回滚资产） |
| `services` | 不处理 | 更新前需停止并卸载的 Windows 服务名列表 |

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

## 构建期默认值覆盖

`src-core/build.rs` 读取 `QSLTD_*` 环境变量（`QSLTD_APP_NAME` / `QSLTD_NAME` / `QSLTD_MANIFEST_URLS` / `QSLTD_HOMEPAGE` / `QSLTD_LAUNCHER_TEMPLATE` / `QSLTD_RETRY_TIMES` / `QSLTD_MAX_VERSIONS` / `QSLTD_SERVICES`）把产品线参数烘焙进 exe；未传的项回落代码内置默认。推荐经 `python scripts/build.py --target launcher --app-name <名称> …` 传入。

## 数据目录

运行数据集中在平台配置目录（Windows 为 `%APPDATA%\<app_name>`，不可用时依次退到 `%LOCALAPPDATA%`、`%PROGRAMDATA%\QsLtdService`、当前目录）：

<div class="info-grid">
  <div class="info-item"><div class="label">app.json</div><div class="value">本地版本记录（UTC 秒级时间戳）；损坏或安装目录不存在时按 0.0.0 触发首次安装</div></div>
  <div class="info-item"><div class="label">app\app_&lt;版本&gt;</div><div class="value">各版本独立安装目录，旧目录作为回滚资产保留</div></div>
  <div class="info-item"><div class="label">downloads\</div><div class="value">下载缓存（完整包与分卷目录），安装成功后自动清理</div></div>
  <div class="info-item"><div class="label">logs\updater.log</div><div class="value">诊断日志，release GUI 进程唯一的事后追溯通道，轮转保留</div></div>
</div>

## 注意事项

::: warning 放行开关
`fail_open` 与 `require_sha256` 决定断网行为与校验强度；二者只在可信内网环境放行，公网环境保持默认。
:::
