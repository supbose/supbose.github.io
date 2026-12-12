---
layout: DocLayout
sidebar: false
title: '聚合音乐 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
---

[← 返回 聚合音乐](/projects/qsm/)

## 介绍

QSM（聚合音乐）是一款 Windows 桌面聚合音乐产品，由 Tauri 2 + Vue 3 桌面客户端与 Flask + musicdl 本机后端服务两个单元组成，提供多音源搜索、播放、下载、测速与转码能力。

本页是全部文档的索引，按「使用指南 / 参考手册 / 部署运维 / 开发维护」四类组织，共 14 篇。每篇都可以单独阅读，跨篇引用使用站内链接。

- 当前版本：客户端 `1.1.5`（根 `package.json`）、服务端 `1.1.6`（`constants.SERVER_VERSION`）
- 运行时要求：Windows 10/11 x64；源码构建需 Node.js、Rust ≥ 1.77.2、Python 3.14、WebView2 Runtime
- 默认端口：后端 `127.0.0.1:52341`（真源 `src-modular/qsm_server/conn.py` 的 `SERVER_PORT`，`BACKEND_PORT` 可覆盖）

## 文档分类

### 使用指南

面向使用者，从安装到日常操作。

| 文档 | 内容 |
| --- | --- |
| [01 安装与首次启动](/projects/qsm/guide/01-getting-started.html) | 三种运行形态、首次启动生成的文件、三步上手与冒烟验证 |
| [02 搜索与下载](/projects/qsm/guide/02-search-and-download.html) | 关键词联想、音质档位、数据源选择、批量下载与下载管理 |
| [03 播放与转码](/projects/qsm/guide/03-playback-and-transcode.html) | 播放条与歌词、播放缓存、视频窗口本地转码、转码管理页 |
| [04 设置与自定义源](/projects/qsm/guide/04-settings-and-sources.html) | 九个设置分区、本机偏好 vs 服务端配置、自定义音源与数据源一览 |

### 参考手册

面向二次开发与排障，给接口、配置、数据与安全边界。

| 文档 | 内容 |
| --- | --- |
| [01 HTTP 接口参考](/projects/qsm/reference/01-api.html) | 全部接口：方法、路径、请求体、SSE 事件、典型响应与分组 |
| [02 配置项](/projects/qsm/reference/02-configuration.html) | 壳侧与后端侧环境变量全表、默认值、来源文件、config.json 主要键 |
| [03 数据模型与文件布局](/projects/qsm/reference/03-data-model.html) | 数据目录结构、config.json、history.db、SongInfo 与缓存/转码产物 |
| [04 安全与限制](/projects/qsm/reference/04-security-and-limits.html) | 回环+无认证前提、Host/Origin 防护、路径白名单、代理语义与已知限制 |

### 部署运维

从本机试跑到生产常驻，以及升级、备份、回滚。

| 文档 | 内容 |
| --- | --- |
| [01 桌面端安装与发版](/projects/qsm/deploy/01-desktop-install.html) | Inno Setup 安装包、WebView2 检测、版本真源与发版产物 |
| [02 后端独立部署](/projects/qsm/deploy/02-backend-deploy.html) | 源码运行、单文件 exe、NSSM 服务三种形态与 Linux 部署 |
| [03 升级、备份与回滚](/projects/qsm/deploy/03-upgrade-rollback.html) | 更新器两阶段流程、版本协商、备份清单与回滚验证 |

### 开发维护

架构、构建测试与故障排查。

| 文档 | 内容 |
| --- | --- |
| [01 架构与请求链路](/projects/qsm/dev/01-architecture.html) | 三层结构、进程模型、搜索→下载数据流、SSE、后端模块划分 |
| [02 构建与测试](/projects/qsm/dev/02-build-and-test.html) | npm / Cargo / PyInstaller 构建命令、验证清单、后端单测 |
| [03 故障排查](/projects/qsm/dev/03-troubleshooting.html) | 端口占用、连不上后端、白屏、乱码、冷启动等按症状处理 |

### 开源协议

许可协议、版权归属与使用边界；协议名与原文地址按真实 LICENSE 取证。

| 文档 | 内容 |
| --- | --- |
| [开源协议与声明](/projects/qsm/license/PROJECT_NOTICE.html) | 采用的许可协议、版权归属、使用与分发边界、协议原文链接 |

## 推荐阅读路径

- **第一次使用**：[安装与首次启动](/projects/qsm/guide/01-getting-started.html) → [搜索与下载](/projects/qsm/guide/02-search-and-download.html) → [播放与转码](/projects/qsm/guide/03-playback-and-transcode.html)
- **部署后端给别人用**：[后端独立部署](/projects/qsm/deploy/02-backend-deploy.html) → [安全与限制](/projects/qsm/reference/04-security-and-limits.html) → [升级、备份与回滚](/projects/qsm/deploy/03-upgrade-rollback.html)
- **接入自己的程序**：[HTTP 接口参考](/projects/qsm/reference/01-api.html) → [配置项](/projects/qsm/reference/02-configuration.html) → [数据模型与文件布局](/projects/qsm/reference/03-data-model.html)
- **用自定义音源**：[设置与自定义源](/projects/qsm/guide/04-settings-and-sources.html) → [安全与限制](/projects/qsm/reference/04-security-and-limits.html)
- **改代码**：[架构与请求链路](/projects/qsm/dev/01-architecture.html) → [构建与测试](/projects/qsm/dev/02-build-and-test.html) → [故障排查](/projects/qsm/dev/03-troubleshooting.html)

## 文档约定

- 示例命令默认在**各仓库根目录**执行；涉及两个仓库时会写明是桌面端仓库还是后端仓库。
- 源码路径写成相对各自仓库根目录的形式（`src-tauri/src/main.rs`、`src-modular/qsm_server/...`），便于直接定位。
- 端口约定：后端默认 `http://127.0.0.1:52341`；前端开发 Vite `5173`（`/api` 代理到后端）。
- 环境变量前缀：壳侧多为 `QSM_` / `QSLTD_`，后端为 `BACKEND_PORT` / `QSM_DATA_DIR` / `QSM_PROXY` 等，完整清单见[配置项](/projects/qsm/reference/02-configuration.html)。
- 「本机」偏好存 localStorage 或 `%LOCALAPPDATA%\qsm\`，「服务端」配置写 `%ProgramData%\qsm\config.json`；站内链接写真实 `.html` 路径（本站 `cleanUrls: false`）。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>文档与源码不一致时以哪个为准？</h4>
    <p>以源码为准。本套文档写的是客户端 1.1.5 / 服务端 1.1.6 的实现；接口、环境变量与脚本参数分别对应 <code>src-modular/qsm_server/routes/</code>、<code>conn.py</code> / <code>constants.py</code>、根 <code>package.json</code>，发现偏差优先核对源码。</p>
  </div>
  <div class="faq-item">
    <h4>为什么要强调 <code>.html</code> 链接？</h4>
    <p>本站 VitePress 关闭了 cleanUrls，页面按真实文件路径生成；站内链接必须写成 <code>/projects/qsm/guide/01-getting-started.html</code> 这种形式，否则会 404。</p>
  </div>
  <div class="faq-item">
    <h4>旧的 client / server / deps 页去哪了？</h4>
    <p>内容已拆分重组进本套四类文档：客户端界面与操作进入使用指南，后端接口与配置进入参考手册，运行形态进入部署运维，架构与构建进入开发维护；依赖页保留但按新格式重写。旧页备份在仓库 <code>_archive/qsm-docs-legacy/</code>，不再单独维护。</p>
  </div>
</div>
