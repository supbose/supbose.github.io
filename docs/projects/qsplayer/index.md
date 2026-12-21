---
layout: DocLayout
sidebar: false
title: '音视频播放器 (qsPlayer)'
tagline: '基于 libmpv 的桌面音视频播放器，支持转码、裁剪与加密视频播放'
tags: [桌面端, Windows, Rust]
icon: /icons/qsplayer.svg
headerIcon: /icons/qsplayer-header.png
headerIconLarge: true
headerIconSize: 80
iconBg: transparent
github: https://cnb.cool/supbose/rust/player/qsPlayer
download: https://cnb.cool/supbose/rust/player/qsPlayer
website: https://qsplayer.traesite.cn/
version: v1.2.17
platform: Windows x64
type: 桌面应用
stack: 'Rust + egui + libmpv'
---

## 项目定位

qsPlayer 是一个 **Rust 单一 crate、多 bin** 的桌面音视频工具集（`Cargo.toml` 内 8 个 `[[bin]]`，其中 6 个维护中、2 个已搁置）。解码、音画同步、seek 与硬件解码全部交给 libmpv，本项目只负责窗口、控件与交互；画面经 mpv render API 直出 GPU 纹理，无 CPU 拷贝。

各功能拆成独立可执行文件，彼此通过**同目录 sibling exe** 或**收件箱目录**协作，不共享进程内存：播放器点「转码 / 剪裁 / 加密」时拉起（或复用）对应窗口，把当前文件经 `--add=<路径>` 或 `%TEMP%\qs*-inbox` 投递过去。UI 全部基于 eframe/egui 自绘。

| 构建单元（维护中） | 入口 | 职责 | 独立部署 | 数据落点 |
| --- | --- | --- | --- | --- |
| `qsPlayer.exe` | `src/main.rs` | 主播放器：媒体/播放列表/快捷键/历史续播/工具箱（需 `audio-meta`、`store-db` feature） | 是，同目录分发 | `%APPDATA%\qsPlayer\qsplayer.db` |
| `qsTranscode.exe` | `src/transcode.rs` | 转码压缩：参数档案、四态按钮、进程级暂停 | 是，由播放器 sibling 拉起 | `%TEMP%\qsTranscode-inbox` |
| `qsCut.exe` | `src/cut.rs` | 视频裁剪：五段布局、入出点区间导出 | 是，由播放器 sibling 拉起 | `%TEMP%\qsCut-inbox` |
| `qsVault.exe` | `src/vault.rs` | 加密容器：`.qsv` 容器、`qsv://` 流式播放（需 `vault-crypto`） | 是，由播放器 sibling 拉起 | `.qsv` 文件 + 许可证 |
| `qsVaultList.exe` | `src/vault_list.rs` | 批量加解密与密钥管理（需 `vault-crypto`） | 是，独立窗口 | `%TEMP%\qsVaultList-inbox` |
| `qsTray.exe` | `src/tray.rs` | 系统托盘常驻，播放器关闭后仍在，双击拉起/激活（无 feature 门槛） | 是，独立进程 | 无持久数据 |

`qsEdit` / `qsEditNew` 已搁置，只在架构篇说明，不列入发版白名单。

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

## 文档导航

| 类别 | 内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引 | [qsPlayer 文档中心](/projects/qsplayer/README.html) |
| 使用指南 | 六个应用各一篇（播放/转码/裁剪/加密/批量/托盘） | [01 qsPlayer 播放器](/projects/qsplayer/guide/01-qsplayer.html) |
| 参考手册 | 命令行参数、配置与快捷键 | [01 命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html) |
| 部署运维 | 构建、分发布局与运行库 | [01 构建与打包](/projects/qsplayer/deploy/01-build-and-package.html) |
| 开发维护 | 架构、各 bin 职责、排障 | [01 架构与工具集](/projects/qsplayer/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/qsplayer/license/PROJECT_NOTICE.html) |

## 整体架构

```text
【播放核心】libmpv2 引擎（render API 直出 GPU 纹理，不经 CPU 拷贝）
      │  解码 / 音画同步 / seek / 硬解
      ▼
【窗口层】eframe 0.37 + glow（禁用 wgpu）
   qsPlayer.exe 主窗口 ──sibling exe──▶ qsTranscode.exe / qsCut.exe / qsVault.exe
        │                                      ▲
        └──窗口已开──▶ %TEMP%/qs<名>-inbox ─────┘（500ms 轮询，.tmp → rename .txt）
   qsVaultList.exe ──一次性令牌──▶ qsPlayer.exe（免输播放，不触发加解密）
   qsTray.exe ──独立常驻──▶ 双击拉起 / 激活播放器

【数据】%APPDATA%/qsPlayer/qsplayer.db（SQLite） | .qsv 容器 + qsv:// | %TEMP%/qs*-inbox
```

各 exe 用 `#[path]` 共享 `fonts` / `kit` / `shell` / `store` / `theme` / `ui` / `win` / `player`，公共窗口符号收敛在 `src/shell.rs`；`src/kit/` 是「设计令牌 → 基础组件 → 页面模板 → 示例数据」四层 UI 模板。跨进程协作三种机制（sibling 拉起、收件箱轮询、一次性令牌）各有适用边界，详见[架构与工具集](/projects/qsplayer/dev/01-architecture.html)。

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · 源码构建</div>
    <div class="value">按 <a href="/projects/qsplayer/deploy/01-build-and-package.html">构建与打包</a> 准备 mpv 库并构建各 bin；图形侧必须保留 <code>glow</code>、禁用 <code>wgpu</code>，否则丢掉硬解零拷贝。</div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · 分发布局</div>
    <div class="value">把维护中的 6 个 exe 放同一目录（sibling 机制依赖同目录），带上运行库；<code>qsTray.exe</code> 由播放器启动时自动拉起，也可独立常驻。打包清单与运行库见 <a href="/projects/qsplayer/deploy/01-build-and-package.html">构建与打包</a>。</div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · 使用说明网站</div>
    <div class="value">先看 <a href="https://qsplayer.traesite.cn/" target="_blank" rel="noopener">qsPlayer 使用说明</a> 的图文流程（首次启动 / 快捷键 / 工具箱 / 格式 / 加密 / 安全边界），再按本站的参数与架构篇深入。源码在仓库 <code>site/</code>，配置见 <code>site/site.config.json</code>。</div>
  </div>
</div>

### 首次使用

1. **准备**：从[构建与打包](/projects/qsplayer/deploy/01-build-and-package.html) 获取各 exe 与运行库，保持 6 个维护中 exe 在同一目录。
2. **启动**：双击 `qsPlayer.exe`，打开媒体即可播放；快捷键与历史续播见[qsPlayer 播放器](/projects/qsplayer/guide/01-qsplayer.html)。
3. **联动**：在播放器点「转码 / 剪裁 / 加密」会拉起对应 sibling exe；若窗口已开，则写 `%TEMP%\qs<名>-inbox` 由目标窗口轮询取走。验证方式是目标窗口出现任务且播放器不被阻塞。
4. **托盘**：播放器启动时会自动拉起同目录 `qsTray.exe`（找不到就静默跳过，不影响播放）；关窗后双击托盘图标应拉起或激活播放器，见[qsTray 系统托盘](/projects/qsplayer/guide/06-qstray.html)。也可单独启动托盘进程。

## 注意事项

::: warning 版本口径
版本号唯一来源是 `package.json` 顶层 `version`（当前 `1.2.17`）；`Cargo.toml` 里的 `0.1.3` 只是包标识，不参与发版命名。仓库自带的 `site/site.config.json` 目前写 `v1.2.15`（官网页面由此动态取版本），属于源码里的独立配置，改版时需单独同步，详见[构建与打包](/projects/qsplayer/deploy/01-build-and-package.html)。
:::

::: tip 已搁置的 bin
`qsEdit`（src/edit.rs）与 `qsEditNew`（src/edit_new.rs）自 2026-11-12 起停止开发，仅留作历史备份、源码零改动；剪辑 / 裁剪能力统一由 qsCut 接管，发版白名单不含这两个 exe。
:::
