---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '编译、校验、必要库、打包常见问题、诊断入口与日志位置'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

本文汇总 launcher 开发与使用中常见问题的定位思路。诊断日志位于 `%APPDATA%\<app_name>\logs\updater.log`，是 release GUI 进程唯一的事后追溯通道。排障时先按「编译 → 更新 → 必要库 → 打包」四段定位，再看日志的失败阶段与镜像地址。

## 核心特性

- 日志：轮转保留的 `logs\updater.log`，记录失败阶段与镜像地址。
- 预览参数：`--preview --stage <F|H>` 离线渲染任意状态屏，无需真实更新。
- `--check-only`：无窗口更新探测，按退出码判断结果。

## 失败阶段定位表

`PhasePayload.failed_stage` 与你看到的界面状态直接对应，先定位阶段再查具体原因：

| 失败阶段 | 界面状态 | 先检查 | 处理 |
| --- | --- | --- | --- |
| 检测（checking） | Error「更新检查失败」 | update.json 的 `manifest_url`；多镜像是否都不可达 | 改地址；硬断网时验证缓存是否能秒开 |
| 下载（downloading） | Error/重试屏 | CDN 可达性；`parts_concurrency`；磁盘空间 | 换镜像；调并发；清 downloads 缓存 |
| 分卷校验 | Error，提示校验失败 | 该卷 `part_sha256` 与下载文件 | 只重下失败卷（设计如此）；CDN 文件损坏则重新上传 |
| 整包校验 | Error | `sha256` 与合并后文件 | 重新打包上传；慎用 `--allow-missing-sha256`（只放行缺值，不放行错误值） |
| 安装（installing） | Error「安装失败」 | `extract_total_mb` / `extract_entry_mb` 上限 | 调高上限（清单可下发，但受内置钳制） |
| 必要库（prereq） | 手动安装屏 | `required_libs` 版本阈值；`_prereq/` 下有无安装包 | 补包；核对内置探测口径（webview2/vcredist/python/nodejs/go/git/dotnet） |
| 提权（elevation） | 卡住/失败 | 是否需 UAC；是否服务占用文件 | 以管理员运行；先停相关服务 |
| 清理（cleanup） | 更新完成但旧版没清 | `max_versions`；旧目录是否被占用 | 下次启动重试；手动删旧 `app_<version>` |

## 诊断证据清单

| 证据 | 位置 / 命令 |
| --- | --- |
| 更新器日志 | `%APPDATA%\<app_name>\logs\updater.log` |
| 当前版本 | `app.json` 的 version；或 `--current-version` 覆盖值 |
| 清单内容 | `curl <manifest_url>` 看 version / sha256 / parts / required_libs |
| 本地安装 | `app\` 下有哪些 `app_<version>` 目录 |
| 下载缓存 | `downloads\` 下的分卷文件是否齐全 |
| 退出码 | `--check-only` 后 `echo %errorlevel%`（0/1/2/3 见 CLI 参考页） |

## 状态屏离线验证

不必真跑一次更新就能复现 UI 状态：`--preview --stage <0-16>` 离线渲染各屏，`--screenshot <路径>` 直接截图。**改了 `phase.rs` 阶段定义或 windui 状态屏渲染后，必须用这两个参数逐个 stage 过一遍**——否则某个 stage_key 没有对应渲染分支，线上表现为白屏/空屏，很难在真更新流程里复现。

::: tip 编译期问题优先看宽松 profile
pkgtool 的 windows-sys 编译崩溃通常是因为误把它纳入 workspace（release profile 被全局覆盖）。先确认 `src-pkgtool` 仍在根 Cargo.toml 的 `exclude` 里，再查代码。
:::

## 注意事项

### 诊断入口

| 入口 | 用途 |
| --- | --- |
| `logs\updater.log` | 事后追溯：失败阶段、镜像地址、错误原文 |
| `--preview --stage <F|H>` | 离线渲染状态屏，验证 UI 不需真实更新 |
| `--check-only` | 无窗口探测，退出码 0=无更新 / 1=失败 / 2=可选 / 3=必须更新 |

### 编译与依赖

<div class="faq">
  <div class="faq-item">
    <h4>找不到 windui / 托盘 API 缺失？</h4>
    <p><code>windui</code> 是绑定本机盘符的路径依赖，且托盘显隐 API 只在 fork 的 <code>feat/tray-set-visible</code> 分支上。按 <code>src-windui/Cargo.toml</code> 注释把该分支 clone 到声明路径，或把 path 依赖改成 git 依赖。</p>
  </div>
  <div class="faq-item">
    <h4>pkgtool 编译偶发访问越界崩溃？</h4>
    <p>来自 windows-sys（rfd 传递依赖）的 rustc 编译问题。pkgtool 独立使用宽松 release profile（<code>opt-level = 2</code> / <code>lto = false</code> / <code>codegen-units = 16</code>）规避；不要把它纳入 workspace。</p>
  </div>
</div>

### 更新与校验

<div class="faq">
  <div class="faq-item">
    <h4>校验失败拒绝安装？</h4>
    <p>整包与分卷双重校验不通过即视为包损坏或被篡改。先确认 CDN 上的包与清单一致；可信内网可临时用 <code>--allow-missing-sha256</code> 放行，公网不建议。</p>
  </div>
  <div class="faq-item">
    <h4>重试耗尽后怎么办？</h4>
    <p>重试屏显示第几次与当前镜像；用「切换镜像源」把可用地址提到首位，或用「前往官网」入口手动获取安装包。已下载分片保留，下次断点续传。</p>
  </div>
  <div class="faq-item">
    <h4>断网双击没反应？</h4>
    <p>离线放行需要 <code>fail_open: true</code>、本地版本有效（非 0.0.0）、安装目录真实存在三个条件同时满足。缺任一条都会落到「更新检查失败」错误屏。</p>
  </div>
  <div class="faq-item">
    <h4>配置改了没生效？</h4>
    <p>检查配置是否在 exe 同目录、是否被命令行参数覆盖（命令行 &gt; update.json &gt; 烘焙默认），并用日志确认读取到的配置路径。</p>
  </div>
</div>

### 必要库与打包

<div class="faq">
  <div class="faq-item">
    <h4>必要库静默参数能被服务端改吗？</h4>
    <p>不能。清单只提供包地址与校验值，探测口径、静默安装参数、落地文件名全部内置在客户端代码里。</p>
  </div>
  <div class="faq-item">
    <h4>打包失败配置会变吗？</h4>
    <p>不会。临时脚本编译失败或超时（300 秒）时 <code>build.json</code> 保持原值，只有编译成功才写回当前项目。</p>
  </div>
</div>

::: warning 安装阶段
安装进行中关窗会被拦截并弹确认，防止装到一半中断；排障时先看 <code>updater.log</code> 的失败阶段与镜像地址。
:::

配置细节见[配置项](/projects/launcher/reference/01-configuration.html)，构建见[构建与发版](/projects/launcher/deploy/01-build-and-release.html)。
