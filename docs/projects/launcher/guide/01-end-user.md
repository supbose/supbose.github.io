---
layout: DocLayout
sidebar: false
title: '终端用户使用'
tagline: '双击即完成检查、下载、校验、安装、补库与启动，含状态屏、断网放行与排障'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

launcherclient 是通用启动器的 Windows 桌面客户端，由 `qsltd-updater-core`（src-core，无 UI 共享核心）与 `launcherclient-windui`（src-windui，wind-ui-rust 原生界面壳）两个 crate 组成。它把「检测 → 下载 → 校验 → 解压安装 → 必要库补齐 → 启动」做成无人值守链路：联网时自动检查并应用更新，断网时按配置退化为纯启动器直接拉起本机已装程序。

本篇面向最终使用者，讲清双击之后每一步发生什么、界面状态屏怎么读、断网 / 强推 / 后台等特殊场景如何处理。分发方如何制作更新包见[pkgtool 打包出包](/projects/launcher/guide/02-pkgtool.html)；配置字段见[配置项](/projects/launcher/reference/01-configuration.html)。

## 核心特性

- **多镜像并发与故障转移**：`manifest_url` 可配多个地址，并发请求取最先成功返回的清单；全部失败才报错。运行时「切换镜像源」把选中地址提到首位。
- **快速启动探测**：启动时用短超时 Client（连接 0.4 秒 / 总 1 秒）并发探测所有镜像；判定硬断网时直接采用 5 分钟 TTL 内的清单缓存秒开。
- **断点续传与并发下载**：分卷以 `.part` 文件保留，暂停后可从断点继续；分卷默认 3 路并发（可配 1~8）。
- **自动重试**：下载 / 解压校验同一环节失败默认自动重试（含首次共 3 次，可配至 10 次）。
- **完整性校验**：默认要求清单提供 SHA256（整包或分卷逐项 `part_sha256`），校验不通过直接拒绝安装。
- **版本目录隔离与回滚**：每个版本装进 `app_<version>` 独立目录，旧版本目录即回滚资产（默认保留 2 份）。
- **强制更新**：由服务端清单 `min_version` / `force_update` 驱动，命中后界面阻断，只能更新或退出。
- **必要库检测与一键补齐**：内置 WebView2 / VC++ / Python / Node.js / Go / Git / .NET 七个组件的只读探测与静默安装，安装包三级取包、全部先 SHA256 校验再执行。
- **离线放行**：`fail_open` 开启且本地存在有效安装时，检查失败不弹任何窗口，直接静默拉起本机程序。
- **单实例互斥**：以独占文件句柄（`updater.lock`）保证同一应用只有一个更新器在跑。
- **按需提权**：常规操作不请求 UAC；仅配置需卸载的 Windows 服务或必要库需管理员时才以 `runas` 副本重启。提权前先把告知写进快照，避免窗口毫无征兆地消失；提权副本携带续跑标记自动续跑，日志中的 `[更新器] 续跑判定` 记录 `resume_update` / `elevated_retry` / `app_dir_anchor` 便于复现二次点击问题。
- **托盘与后台模式**：下载中可「切到后台」，右下角出现状态浮窗，可再收成胶囊；快捷键 `Ctrl+Alt+F` 展开 / `Ctrl+Alt+C` 收起。
- **完整状态屏**：`src-windui` 按阶段键渲染检查 / 发现 / 下载 / 校验 / 安装 / 完成 / 最新 / 错误 / 重试 / 可选 / 强制及必要库 6 屏，共 18 个预览阶段（`--preview --stage 0-17`）。轻量的六态模态弹窗客户端见[lite 精简版](/projects/launcher/guide/03-lite.html)。

## 使用场景

- **终端用户日常升级**：双击图标即完成全流程，无需关心 VC++、WebView2 等运行库；下载中可暂停保留断点或切到后台由托盘继续。
- **分发方程序发布通道**：配合 pkgtool 产出分卷包 + 清单，上传 CDN 后客户端即可检测升级。
- **断网应急**：`fail_open` 开启、本地版本有效、安装目录真实存在三个条件同时满足时，断网双击不弹窗直接静默拉起本机程序。
- **安全补丁强推**：服务端标记 `force_update` 后阻断跳过入口，确保 CVE 级补丁送达。
- **客户端集成检测**：其他程序用 `--check-only` 做无窗口更新探测，按退出码分支处理（见[命令行与清单契约](/projects/launcher/reference/02-cli-and-manifest.html)）。

## 快速上手

### 前置条件

| 项 | 说明 |
| --- | --- |
| 系统 | Windows x64；需 WebView2 Runtime（必要库组件可自动补齐） |
| 分发侧配置 | `launcherclient.exe` 与 `update.json` 同目录分发，`update.json` 指向可信更新源 |
| 网络 | 联网走完整更新链路；断网需 `fail_open: true` 且本地已有有效安装才能静默启动 |
| 权限 | 常规更新不需要管理员；涉及服务卸载 / 管理员级必要库时才弹 UAC |

### 操作步骤

1. **双击启动器**：自动完成启动清理、读取本地版本，并并发探测所有更新源地址。
2. **按界面提示操作**：发现新版本点「立即更新」；已是最新则直接点「开始启动」拉起目标程序；可选更新时也可点「跳过」。
3. **等待自动完成**：下载 → SHA256 校验 → 解压安装 → 必要库补齐 → 自动拉起程序，全程无需干预。
4. **按需切后台**：下载中点「切到后台」，托盘浮窗继续显示进度；`Ctrl+Alt+F` 展开 / `Ctrl+Alt+C` 收起。

单实例应用：重复双击不会产生多个窗口；已有实例运行时新启动自动退出。

### 验证一次更新是否成功

| 检查点 | 位置 / 方法 | 期望 |
| --- | --- | --- |
| 目标程序被拉起 | 更新完成后自动启动 | 新版本程序窗口出现 |
| 版本记录更新 | `%APPDATA%\<app_name>\app.json` | 版本变成清单里的新版本（UTC 秒级时间戳） |
| 新版本目录存在 | `app\app_<新版本>\` | 独立目录生成 |
| 下载缓存已清理 | `downloads\` | 安装成功后自动清空 |
| 无异常日志 | `logs\updater.log` | 无 ERROR 级失败记录 |

## 界面状态屏

UI 按阶段快照（`stage_key`）渲染对应状态屏：检测中 / 发现新版本 / 可选更新 / 下载中 / 已暂停 / 校验中 / 解压安装中 / 更新完成 / 已是最新 / 错误 / 重试中 / 强制更新。必要库环节另有独立文案屏：预检 / 下载 / 安装 / 复查 / 失败 / 手动安装清单。

开发期可用 `--preview --stage <0-17>` 离线渲染任意状态屏，无需真实更新（见[故障排查](/projects/launcher/dev/02-troubleshooting.html)）。

::: tip 防中断
安装进行中主按钮禁用，点关闭、按 Esc 或 Alt+F4 都会弹出确认遮罩，防止安装到一半中断。
:::

## 配置

用户通常不改配置；需要调整更新源 / 放行策略时见[配置项](/projects/launcher/reference/01-configuration.html)。与体验直接相关的开关：

| 配置项 | 默认 | 对使用的影响 |
| --- | --- | --- |
| `manifest_url` | 内置地址 | 决定从哪下载更新，支持多镜像数组 |
| `fail_open` | `false` | 开启后断网可静默启动本地版本 |
| `require_sha256` | `true` | 关闭后放行无校验值的包（仅可信内网） |
| `parts_concurrency` | `3` | 分卷并发数，CDN 限速时调大 |
| `required_libs_enabled` | `true` | 关闭后不检测、不补齐运行库 |

## 界面状态机

更新器的每个界面屏由 `src-core/phase.rs` 的 `Stage` 枚举驱动，UI 按 `stage_key` 快照渲染。八个状态与转移：

| Stage | stage_key | 触发 | 用户可操作 |
| --- | --- | --- | --- |
| `Checking` | `checking` | 启动后探测镜像/拉清单 | 等待；可跳过（若非强制） |
| `Downloading` | `downloading` | 清单就绪，开始并发下载分卷 | 可暂停/取消；显示进度、速度 |
| `Installing` | `installing` | 校验通过，解压安装到版本目录 | 等待，勿关电源 |
| `UpToDate` | `up-to-date` | 本地版本 ≥ 清单版本且无强制 | 关闭，直接进程序 |
| `Available` | `available` | 检测到新版本且可跳过 | 立即更新 / 稍后 |
| `Done` | `done` | 安装 + 必要库 + 拉起完成 | 完成 |
| `Error` | `error` | 任阶段失败且重试耗尽 | 重试 / 手动处理 |
| `ForceUpdate` | `force-update` | 首次安装、命中 `min_version` 门槛或 `force_update` | **不可跳过**，必须更新 |

`--preview --stage <0-17>` 可离线渲染各屏做 UI 验证，不必真的跑一次更新：0 检测中、1 发现新版本、2 下载中、3 校验中、4 安装中、5 完成、6 已是最新、7 错误、8 重试中、9 可选更新、10 强制更新、11–16 必要库六屏、17 手动安装提示。开发期还有 `--screenshot <路径>` 直接截图。

::: tip 暂停态
暂停时徽标文案会切到「已暂停」屏，`stage_key` 据此分流——这是 `phase.rs` 里明确处理的分支，不是 bug。
:::

## 注意事项

### 排障决策树

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 断网双击没反应 | `fail_open` / 本地版本 / 安装目录 | 三条件须同时满足：`fail_open: true`、本地版本非 0.0.0、安装目录真实存在；缺任一落到「更新检查失败」屏 |
| 校验失败拒绝安装 | CDN 包与清单是否一致 | 先确认包未被篡改；可信内网可用 `--allow-missing-sha256` 临时放行，公网不建议 |
| 重试耗尽 | 当前镜像是否可达 | 用「切换镜像源」把可用地址提到首位，或「前往官网」手动获取；分片保留下次续传 |
| 强推无法跳过 | 清单 `min_version` / `force_update` | 命中后界面阻断是预期行为，只能更新或退出 |
| 重复双击出现多个窗口 | 单实例锁 | 正常不会出现；若出现检查 `updater.lock` 是否被占用残留 |

<div class="faq">
  <div class="faq-item">
    <h4>「取消 / 停止重试」会回滚吗？</h4>
    <p>不会，这几枚按钮当前是关窗退出语义；已下载分片保留，下次启动断点续传。安装阶段关窗会被拦截并弹确认。</p>
  </div>
  <div class="faq-item">
    <h4>校验失败拒绝安装怎么办？</h4>
    <p>整包与分卷双重校验不通过即视为包损坏或被篡改。可信内网可由分发方把 <code>require_sha256</code> 设为 false 持久放行，或用 <code>--allow-missing-sha256</code> 临时放行；公网环境不建议。</p>
  </div>
  <div class="faq-item">
    <h4>界面文案能切换语言吗？</h4>
    <p>当前版本界面文案内置于程序，暂未提供语言切换；文案外置在后续规划中。</p>
  </div>
  <div class="faq-item">
    <h4>下载中切到后台，更新还会继续吗？</h4>
    <p>会。下载在后台线程继续，托盘浮窗显示进度；<code>Ctrl+Alt+F</code> 展开窗口、<code>Ctrl+Alt+C</code> 收起。</p>
  </div>
</div>

更多参数见[命令行与清单契约](/projects/launcher/reference/02-cli-and-manifest.html)，开发者排障见[故障排查](/projects/launcher/dev/02-troubleshooting.html)。
