---
layout: DocLayout
sidebar: false
title: '聚合音乐 (QSM)'
tagline: '聚合多个音乐源，一站式搜索、播放与下载的桌面音乐客户端'
tags: [桌面端, Windows, Tauri]
icon: /icons/qsm.svg
iconBg: 'linear-gradient(135deg, rgba(76,154,243,0.25), rgba(76,154,243,0.08))'
github: https://cnb.cool/supbose/qsm
download: ''
website: https://qsm.us.ci/
version: v1.1.5
platform: Windows x64
type: 桌面应用
stack: '前端 Vue3 / 后端 Rust + Python'
---

## 项目定位

QSM（聚合音乐）是一款 Windows 桌面聚合音乐产品，由**两个可独立构建、独立部署的单元**组成：

- **桌面客户端**（[cnb.cool/supbose/qsm](https://cnb.cool/supbose/qsm)）：Tauri 2 壳（Rust）+ Vue 3 前端，负责窗口与托盘、后端进程监管、搜索/播放/下载/转码的全部界面交互，以及随包 ffmpeg 的本地播放转码
- **后端服务 musicdl-server**（[cnb.cool/supbose/python/musicdl-server](https://cnb.cool/supbose/python/musicdl-server)）：Python Flask + waitress + musicdl，监听 `127.0.0.1:52341`，提供搜索、下载、测速、转码、自定义音源等全部业务能力

一次关键词搜索即可并发检索数十个国内外音乐平台；后端只监听本机回环地址，安装即可用，也可注册为 Windows 服务独立常驻。

## 子项目导航

| 子项目 | 构建单元 | 说明 | 文档 |
|---|---|---|---|
| 桌面客户端 | `frontend/`（Vue 3 + Vite）+ `src-tauri/`（Rust 壳，产出 `qsm.exe`） | 界面交互、后端监管、本地 ffmpeg 转码、自动更新 | [桌面客户端](/projects/qsm/client.html) |
| 后端服务 | `src-modular/`（Flask + musicdl，产出 `qsm-server.exe`） | 音乐源聚合、SSE 流式搜索/下载/测速、播放缓存、转码引擎、自定义音源运行时 | [后端服务](/projects/qsm/server.html) |

## 整体使用流程

### 架构与分工

```
qsm.exe（Tauri 壳）
 ├─ splash / main / videoPlayer 三个窗口（Vue 3 前端）
 ├─ 启动监管：更新检测 → 拉起后端（服务/进程）→ /api/health 闸门
 ├─ 本地能力：ffmpeg 播放转码、asset:// 直读、托盘、打开文件夹
 └─ 前端业务流量（REST + SSE）──直连──▶ 127.0.0.1:52341
                                        qsm-server.exe（Flask + waitress）
                                        ├─ musicdl：60+ 内置源 + 自定义源
                                        ├─ 下载 / 播放缓存 / 转码 / 测速调度
                                        └─ %ProgramData%\qsm\（数据、日志、配置）
```

Rust 壳**不中转业务数据**：搜索、下载、测速等全部由前端 `fetch`/axios 直连后端 HTTP 接口（含 SSE 流）；壳只提供 `get_backend_info` 等元数据命令与本机能力。因此后端也可以完全独立部署（甚至指向远端地址），客户端设置页改「API 地址」即可热切换。

### 典型流程（客户端 + 服务端如何配合）

1. **启动**：双击 `qsm.exe` → 壳先走更新检测（同目录 `launcherclient.exe`），再按「已注册服务 → nssm 注册服务 → 直接拉起 `qsm-server.exe` 进程」的顺序确保后端就绪，通过 `/api/health` 闸门后显示主窗口；连不上则停在「无法连接后端」窗口并可重试/诊断端口占用
2. **搜索**：前端 `POST /api/search`（SSE），后端并发跑所选源、按码率档位裁剪与结果校验，逐源/逐批推回结果
3. **播放**：`<audio>` 直接挂后端缓存文件地址（`/api/cache-file`）或经 `asset://` 读本机缓存；视频走独立播放器窗口，WebView2 解不了的编码由壳内 ffmpeg 本地转码
4. **下载**：前端把搜索结果条目原样回传 `POST /api/download`（SSE），后端逐首下载、按配置搬运到目标目录（默认 `用户目录\Downloads\qsm-download`）、可选自动转码
5. **测速**：后端每 24 小时自动测速一轮并落盘结果，客户端启动只读 `/api/speedtest/summary`，据此收敛搜索页可见源

<Tip>第一次使用只需三步：打开应用 → 搜索 → 播放或下载。详细界面操作见[桌面客户端页](/projects/qsm/client.html)，API 与部署见[后端服务页](/projects/qsm/server.html)。</Tip>

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>后端安全边界是什么？</h4>
    <p>后端仅监听 127.0.0.1 且无任何认证（有 Host/Origin 防护，挡浏览器跨站，不挡本机进程）。请勿通过代理或端口转发把它暴露到局域网 / 公网，否则任何能访问该端口的程序都可调用全部接口。</p>
  </div>
  <div class="faq-item">
    <h4>客户端与后端必须版本配套吗？</h4>
    <p>接口契约版本经 `/api/health` 的 `api_version` 协商（当前为 2，前端断言同值）。两端版本号独立维护：客户端以仓库根 `package.json`（当前 1.1.5）为真源，服务端以 `SERVER_VERSION`（当前 1.1.6）为准。</p>
  </div>
  <div class="faq-item">
    <h4>想只跑后端、不用桌面端？</h4>
    <p>可以。musicdl-server 支持源码直接运行（`py -3.14 src-modular\app.py`）、单文件 exe 双击运行、NSSM 注册 Windows 服务三种形态，本机任何程序都可直接调用其 HTTP API。</p>
  </div>
</div>
