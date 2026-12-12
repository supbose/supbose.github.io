---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '端口占用、连不上后端、白屏、乱码、冷启动等按症状处理'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

本篇按**症状**给处理顺序，而不是只列错误码。QSM 是壳 + 前端 + 后端三进程协作，问题常出现在进程衔接处：后端没起来、端口被占、日志乱码、冷启动超时。定位时先看两端日志（见[数据模型与文件布局](/projects/qsm/reference/03-data-model.html)）。

## 核心特性

### 按症状排查表

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 停在「无法连接后端」窗口 | 后端进程/服务是否在跑、`/api/health` 是否通 | 设置页手动启动后端；诊断端口占用；确认 `qsm-server.exe` 与 `qsm.exe` 同目录 |
| 端口 52341 被占用 | `netstat -ano \| findstr :52341` | 结束占用进程；临时改端口统一用 `BACKEND_PORT`（三处常量别单独改） |
| dev 启动秒退、无窗口 | 是否已有 qsm 实例 | 退出生产版 qsm（含安装版）后再 `npm run dev:tauri`；脚本会提示已有实例 PID |
| 日志中文全是 `??` 或替换符 | 后端输出编码 | 壳侧 `encoding_rs` 解 GBK/cp936；NSSM 服务固化 `PYTHONIOENCODING=utf-8`、`PYTHONUTF8=1` |
| 启动后长时间无响应 | onefile 冷启动解压 | 首次解压可达数秒，就绪等待默认 20s；超时看日志，不要反复双击 |
| 白屏 / 界面不加载 | WebView2 Runtime、`frontend/dist` | 确认 WebView2 已装；重新 `npm run build`；清 `%LOCALAPPDATA%\qsm\` 缓存 |
| 所有音乐源静默失败 | 代理环境变量 | 启动期应清空系统代理并置 `NO_PROXY=*`；需要代理只设 `QSM_PROXY` |
| .js 自定义源导入失败 | PATH 上是否有 `node` | 安装 Node.js 并确保 `node` 在 PATH；.py 源不受影响 |
| 下载解析失败 | 回传条目字段是否被改 | `/api/download` 要原样回传搜索结果，勿删 `source` 与源内标识字段 |
| 搜索音质不符预期 | 码率校验/降级 | 超限被丢弃计入 `dropped`；无货按 128→320→最高降级并打 `quality_fallback` |

### 日志位置

- 壳日志：`%LOCALAPPDATA%\qsm\logs\qsm-YYYYMMDD.log`（按日轮转，panic 也写这里）。
- 服务端日志：`%ProgramData%\qsm\logs\server.log`（5MB × 3 轮转），`pnpm logs` 可实时跟踪。
- release 是 GUI 子系统、无控制台，启动失败只进日志——反馈问题请附当日两端日志。

## 使用场景

- **连不上后端**：从状态点红 → health → 进程/服务 → 端口占用，按顺序排查。
- **改了配置不生效**：区分本机偏好（localStorage，`%LOCALAPPDATA%\qsm\`）与服务端配置（`%ProgramData%\qsm\config.json`）；环境变量改动需重启。
- **升级后异常**：先确认 `api_version` 是否匹配、两端版本是否配套，见[升级、备份与回滚](/projects/qsm/deploy/03-upgrade-rollback.html)。

## 快速上手

```bash
# 1. 看端口与监听地址（应显示 127.0.0.1:52341）
netstat -ano | findstr :52341

# 2. 探活后端
curl http://127.0.0.1:52341/api/health

# 3. 看服务端日志尾部
powershell -command "Get-Content '%ProgramData%\qsm\logs\server.log' -Tail 30"

# 4. 看壳当日日志（按日期替换文件名）
powershell -command "Get-Content '%LOCALAPPDATA%\qsm\logs\qsm-YYYYMMDD.log' -Tail 30"
```

验证：health 返回 ok、日志无 panic/异常堆栈、端口绑定在回环。

## 配置

排查时常用的覆盖项：`BACKEND_PORT`（端口）、`QSM_DATA_DIR`（独立数据目录）、`QSM_BACKEND_URL`（只连远端）、`QSM_USE_SERVICE=0`（跳过服务走进程兜底）、`QSM_SERVER_READY_TIMEOUT`（就绪等待上限）。完整清单见[配置项](/projects/qsm/reference/02-configuration.html)。

## 分阶段排查树

按启动→连接→功能三个阶段走，不同阶段看不同证据，别一上来就重装：

```text
【阶段 1：启动不起来】
  ├─ 双击没反应 → release 是 GUI 子系统无控制台 → 看 %LOCALAPPDATA%\qsm\logs\ 当日日志
  ├─ dev 启动秒退 → 已有 qsm 实例（单实例机制）→ 退出生产版再 npm run dev:tauri
  └─ 长时间无响应 → onefile 首次解压数秒 → 等，别反复双击

【阶段 2：连不上后端】
  ├─ curl /api/health 不通
  │    ├─ netstat 看端口 → 被占：结束进程或设 BACKEND_PORT
  │    ├─ 没监听 → 后端进程/服务没起来：设置页手动启动
  │    └─ 监听在 0.0.0.0 → 配置被改坏，安全前提破坏
  └─ health 通但界面红点 → 远端 API 模式（壳不探活）→ 看前端 fetch 报错

【阶段 3：功能异常】
  ├─ 所有源失败 → 代理变量：应清空系统代理、只认 QSM_PROXY
  ├─ 单源失败 → 正常，换源；看 SSE source_error.error
  ├─ .js 源导入失败 → PATH 有 node 吗
  ├─ 下载解析失败 → 条目没原样回传，删了 source/标识字段
  ├─ 播放缓存 404 → v2 起成品不剪切；若仍见"已被剪切走"是旧版或缓存被手动清
  └─ 音质不符 → 超限 dropped / 无货 quality_fallback，查 SSE 事件
```

## 证据清单与获取命令

报问题时附这几项，能省掉一轮往返：

| 证据 | 命令 / 位置 |
| --- | --- |
| 两端版本 | `curl .../api/health` 的 `version` / `musicdl_version` / `api_version`；应用「关于」页版本 |
| 端口与绑定 | `netstat -ano \| findstr :52341` |
| 服务端日志尾部 | `powershell -command "Get-Content '%ProgramData%\qsm\logs\server.log' -Tail 30"` |
| 壳当日日志 | `powershell -command "Get-Content '%LOCALAPPDATA%\qsm\logs\qsm-YYYYMMDD.log' -Tail 30"` |
| 数据目录 | `dir "%ProgramData%\qsm\"` 看 config.json / history.db 是否存在 |
| 环境变量 | `set QSM_` / `set BACKEND_PORT`（确认有没有残留覆盖） |

::: warning release 无控制台
exe 是 GUI 子系统，panic 与后端启动失败只进日志文件，不会弹窗也不会输出到命令行。从终端启动看不到任何错误是正常的——要去读日志。
:::

## 注意事项

::: tip 排查顺序
先看日志 → 再探活 health → 再查进程/服务 → 最后查端口占用。多数「连不上后端」是后端进程没起来或被单实例挡住。
:::

- **壳不自动重启崩溃的后端**：设计如此，需用户在设置页手动重启；不要期待壳自愈。
- **远端 API 时壳不探活**：`https://` 远端直接放行主界面，连不通要看前端 fetch 报错而非壳日志。
- **安全相关异常**（端口被外部访问、疑似滥用）见[安全与限制](/projects/qsm/reference/04-security-and-limits.html)。
- 后端接口等价守护失败时跑 `pnpm verify:modular`，见[构建与测试](/projects/qsm/dev/02-build-and-test.html)。

<div class="faq">
  <div class="faq-item">
    <h4>后端崩溃后壳为什么不自愈重启？</h4>
    <p>设计如此：壳只监控状态点、不 kill 也不重启后端。后端中途崩溃需用户在设置页手动重启，避免自动重启掩盖反复崩溃的根因。</p>
  </div>
  <div class="faq-item">
    <h4>远端 API 模式下为什么壳日志没有连接信息？</h4>
    <p>设置页填了 <code>https://</code> 远端地址后壳跳过本机探活与自启动、直接放行主界面；此时连不通要看前端 fetch 报错（浏览器 / WebView 控制台），而非壳日志。</p>
  </div>
  <div class="faq-item">
    <h4>改了端口常量为什么没生效？</h4>
    <p>端口三处默认值（<code>config.rs</code> / <code>config.js</code> / <code>conn.py</code>）都是 52341，临时改请统一用 <code>BACKEND_PORT</code> 环境变量覆盖，不要单独改某个常量——漏改一处就会出现「代理转到 52341 但客户端连 52342」的难查问题。</p>
  </div>
</div>
