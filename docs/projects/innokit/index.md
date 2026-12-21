---
layout: DocLayout
sidebar: false
title: 'Inno Setup 打包工具 (inno-kit)'
tagline: '图形化 Windows 安装包制作工具，配置集中、打包一键完成'
tags: [工具, Windows, 安装器]
icon: /icons/innokit.svg
headerIcon: /icons/innokit-header.png
headerIconLarge: true
headerIconSize: 80
iconBg: transparent
github: https://cnb.cool/supbose/rust/wind-ui/inno-setup-rust
download: https://cnb.cool/supbose/rust/wind-ui/inno-setup-rust
website: https://37o3u85x3zk0c8z1k2a.traesite.cn/
version: v0.0.14
platform: 'Windows x64'
type: 开发者工具
stack: 'Rust + Wind UI + Inno Setup 6.7.3'
---

## 项目定位

inno-kit（仓库名 `inno-setup-rust`，产品自称 **inno-build-lite**）是一套基于 **Inno Setup 6.7.3（Unicode）** 的 Windows 客户端安装打包模板，配了一个图形化配置台。当前版本 `0.0.14`，以仓库根 `package.json` 的 `version` 为唯一真源；打包产物名里的版本号来自图形配置台里填写的构建版本，与模板版本是两个独立口径，仓库 `https://cnb.cool/supbose/rust/wind-ui/inno-setup-rust`。

它解决的是「每次发版都要手改 Inno Setup 脚本」的痛点。设计上两条铁律：

- **`build.json` 是唯一数据源**：应用信息、版本、GUID、编译开关、附加来源全在这一个 JSON 里。
- **`Main.iss` 模板永不改写**：每次打包生成临时脚本（`Main.temp.<pid>.<随机>.iss`）再编译，结束自动清理；**只有编译成功才写回 `build.json`**，失败 / 超时保持原值。

随包携带 Inno Setup 编译器（最小集约 12 MB）在 `release/Inno Setup/`，目标机器无需另装；使用方式就是双击 `release/inno-build-gui.exe`，无需 Python / Node 环境。默认打 x64 包，安装到 `{localappdata}`（每用户目录），不检测、不下载、不安装任何运行时库。

四类专题文章入口见下表。

## 文档导航

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

| 分类 | 覆盖内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [inno-kit 文档中心](/projects/innokit/README.html) |
| 使用指南 | 图形化配置台出包：版本 / GUID / 多项目 / 附加来源 / 后台打包 | [01 制作安装包](/projects/innokit/guide/01-build-installer.html) |
| 参考手册 | build.json 全字段、编译器探测顺序、产物目录与环境变量 | [01 配置项](/projects/innokit/reference/01-configuration.html) |
| 部署运维 | 重新构建配置台、发布目录布局、安装包排障 | [01 构建与发布](/projects/innokit/deploy/01-build-and-release.html) |
| 开发维护 | 配置台分层、五阶段打包流程、临时脚本机制与故障排查 | [01 架构与组件](/projects/innokit/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/innokit/license/PROJECT_NOTICE.html) |

## 整体架构

```text
用户（双击 release/inno-build-gui.exe）
        │ 图形化配置台（Rust/windui，release 版无控制台）
        ▼
┌────────────────────────────────────────────┐
│ release/inno/                              │
│  ├ build.json      唯一数据源（当前生效配置）  │
│  ├ Main.iss        主脚本模板（永不改写）      │
│  ├ profiles/       多项目：<名>.json + active.txt │
│  ├ include/ lang/ libs/ resource/           │
└────────────────────────────────────────────┘
        │ 后台线程：合并配置 → 生成 Main.temp.<pid>.<随机>.iss
        ▼
release/Inno Setup/ISCC.exe（随包编译器）
        │ 编译（进度按阶段推进，失败标红）
        ▼
release/dist/launcherclient_<version>.exe   ← 产物
```

分层职责：配置台只负责编辑配置与触发打包；`build.json` 是所有设置的落点；`Main.iss` 作为只读模板，与运行期配置解耦；编译器把配置渲染成临时脚本后编译出安装包。打包成功后才把界面的值写回 `build.json`，保证失败不留脏配置。

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · 随包配置台（推荐）</div>
    <div class="value">双击 <code>release/inno-build-gui.exe</code>，无需 Python / Node</div>
  </div>
  <div class="info-item">
    <div class="label">编译器来源</div>
    <div class="value">随包 <code>release/Inno Setup/ISCC.exe</code>（6.7.3 Unicode），目标机免装</div>
  </div>
  <div class="info-item">
    <div class="label">配置入口</div>
    <div class="value"><code>release/inno/build.json</code>，或直接编辑 JSON</div>
  </div>
  <div class="info-item">
    <div class="label">产物目录</div>
    <div class="value"><code>release/dist/</code>，名如 <code>launcherclient_1.1.6.exe</code></div>
  </div>
</div>

### 首次使用

1. 确认 `release/Inno Setup/ISCC.exe` 存在（随包携带，正常无需处理）。
2. 双击 `release/inno-build-gui.exe` 打开配置台。
3. 在界面里改应用信息 / 版本 / GUID，确认 `sourceMain` 指向要打包的客户端 exe。
4. 点「开始打包」（或「修订号 +1 并打包」），后台线程编译，界面不卡。
5. 成功后产物在 `release/dist/`；到测试机装一次验证运行时行为。
6. 出问题时用 `launcherclient_1.1.6.exe /LOG=install-debug.log` 抓安装日志。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>改了 version 为什么还打到旧客户端？</h4>
    <p>递增 <code>version</code> 不会自动改 <code>sourceMain</code> 里的路径版本号（如 <code>dist\1.1.4\</code>）。升级时须手动同步 <code>sourceMain</code> 指向新客户端 exe，否则打到旧版本。</p>
  </div>
  <div class="faq-item">
    <h4>换 GUID 意味着什么？</h4>
    <p>GUID 是应用的 AppId。换 GUID = 被系统视为全新应用（可与旧版共存），不是升级覆盖。想原地升级就保持 GUID 不变、只递增 version。</p>
  </div>
  <div class="faq-item">
    <h4>为什么有两个 Python 打包脚本却不能用？</h4>
    <p><code>scripts/build.py</code> 与 <code>build_gui.py</code> 的路径写死在项目根（<code>ROOT/build.json</code>），而当前配置已迁到 <code>release/inno/</code>，故在当前目录结构下无法直接使用。日常打包请用 Rust 配置台；源码保留供参考。</p>
  </div>
  <div class="faq-item">
    <h4>Main.iss 能直接改吗？</h4>
    <p>不建议。约定是 <code>Main.iss</code> 模板永不改写、配置集中在 <code>build.json</code>。要定制安装包行为，改配置字段或使用 <code>extraSources</code> 追加文件，而不是改模板。</p>
  </div>
</div>

完整配置字段见[配置项](/projects/innokit/reference/01-configuration.html)。
