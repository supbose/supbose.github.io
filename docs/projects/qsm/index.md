---
layout: DocLayout
sidebar: false
title: '聚合音乐 (QSM)'
tagline: '聚合多个音乐源，一站式搜索、播放与下载的桌面音乐客户端'
tags: [桌面端, Windows, Tauri]
icon: /icons/qsm.svg
headerIcon: /icons/qsm-header.png
headerIconLarge: true
headerIconSize: 80
iconBg: transparent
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

- **桌面客户端**（[cnb.cool/supbose/qsm](https://cnb.cool/supbose/qsm)）：Tauri 2 壳（Rust）+ Vue 3 前端，负责窗口与托盘、后端进程监管、搜索/播放/下载/转码的全部界面交互，以及随包 ffmpeg 的本地播放转码。
- **后端服务 musicdl-server**（[cnb.cool/supbose/python/musicdl-server](https://cnb.cool/supbose/python/musicdl-server)）：Python Flask + waitress + musicdl，监听 `127.0.0.1:52341`，提供搜索、下载、测速、转码、自定义音源等全部业务能力。

一次关键词搜索即可并发检索数十个国内外音乐平台；后端只监听本机回环地址，安装即可用，也可注册为 Windows 服务独立常驻。

## 文档导航

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

| 分类 | 覆盖内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [QSM 文档中心](/projects/qsm/README.html) |
| 使用指南 | 安装上手、搜索下载、播放转码、设置与自定义音源 | [安装与首次启动](/projects/qsm/guide/01-getting-started.html) |
| 参考手册 | HTTP 接口、配置项、数据模型、安全与限制 | [HTTP 接口参考](/projects/qsm/reference/01-api.html) |
| 部署运维 | 桌面安装包、后端三种形态、升级与备份回滚 | [桌面端安装与发版](/projects/qsm/deploy/01-desktop-install.html) |
| 开发维护 | 架构链路、构建测试、故障排查 | [架构与请求链路](/projects/qsm/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/qsm/license/PROJECT_NOTICE.html) |

## 整体架构

```text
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

Rust 壳**不中转业务数据**：搜索、下载、测速等全部由前端 `fetch`/axios 直连后端 HTTP 接口（含 SSE 流）；壳只提供 `get_backend_info` 等元数据命令与本机能力。因此后端也可以完全独立部署（甚至指向远端地址），客户端设置页改「API 地址」即可热切换。细节见[架构与请求链路](/projects/qsm/dev/01-architecture.html)。

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · 桌面安装包（推荐）</div>
    <div class="value">Inno Setup 打出的安装包，qsm.exe 与 qsm-server.exe 同目录，装完即用，不配端口</div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · 后端独立服务</div>
    <div class="value">qsm-server.exe 直接运行，或 NSSM 注册 QsmMusicDlServer 常驻；监听 127.0.0.1:52341</div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · 源码开发</div>
    <div class="value">前端 npm run dev:tauri，后端 py -3.14 src-modular/app.py，适合改代码调试</div>
  </div>
  <div class="info-item">
    <div class="label">安全前提</div>
    <div class="value">后端无认证、仅回环；不要暴露到局域网/公网，详见注意事项与[安全设计](/projects/qsm/reference/04-security-and-limits.html)</div>
  </div>
</div>

### 首次使用

1. 安装后双击 `qsm.exe`，等状态点变绿（后端 `/api/health` 闸门放行）。
2. 在「搜索」页输入歌名，选择音质档位与数据源，点行内播放或勾选后批量下载。
3. 建议先到「设置 → 数据源测速」跑一轮，搜索页会自动收敛到达标源。
4. 播放/转码的本地行为与参数见[播放与转码](/projects/qsm/guide/03-playback-and-transcode.html)。
5. 需要改本机配置或接入远端后端时见[设置与自定义源](/projects/qsm/guide/04-settings-and-sources.html)；升级与备份入口见[升级、备份与回滚](/projects/qsm/deploy/03-upgrade-rollback.html)。

::: tip
第一次使用只需三步：打开应用 → 搜索 → 播放或下载。后端由壳自动监管，正常无需手动干预。
:::

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>后端安全边界是什么？</h4>
    <p>后端仅监听 127.0.0.1 且无任何认证（有 Host/Origin 防护，挡浏览器跨站，不挡本机进程）。请勿通过代理或端口转发把它暴露到局域网 / 公网，否则任何能访问该端口的程序都可调用全部接口。</p>
  </div>
  <div class="faq-item">
    <h4>客户端与后端必须版本配套吗？</h4>
    <p>接口契约版本经 `/api/health` 的 `api_version` 协商（当前为 2，前端断言同值）。两端版本号独立维护：客户端以仓库根 `package.json` 为真源（当前 1.1.5），服务端以 `constants.SERVER_VERSION` 为准（当前 1.1.6）。</p>
  </div>
  <div class="faq-item">
    <h4>想只跑后端、不用桌面端？</h4>
    <p>可以。musicdl-server 支持源码运行（`py -3.14 src-modular\app.py`）、单文件 exe 双击运行、NSSM 注册 Windows 服务三种形态，本机任何程序都可直接调用其 HTTP API，见[后端独立部署](/projects/qsm/deploy/02-backend-deploy.html)。</p>
  </div>
</div>
