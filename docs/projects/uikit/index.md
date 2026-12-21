---
layout: DocLayout
sidebar: false
title: 'ui-kit (egui)'
tagline: '基于 egui 0.37 的独立 UI 组件库，令牌化主题，57 个按需编译组件模块'
tags: [组件库, Rust, egui]
icon: /icons/uikit.svg
headerIcon: /icons/uikit-header.png
headerIconLarge: true
headerIconSize: 80
iconBg: transparent
github: https://cnb.cool/supbose/rust/egui/ui-kit
download: ''
website: ''
version: v0.0.3
platform: '跨平台（egui 支持的系统）'
type: Rust Library
stack: 'Rust + egui 0.37'
---

## 项目定位

ui-kit（crate 名 `egui-ui-kit`，lib 名 `egui_ui_kit`）是一套基于 **egui 0.37** 的独立 UI 组件库，供 Rust 开发者在自建 egui 应用中直接复用组件。当前版本 **0.0.3**，edition 2024，`rust-version = 1.99.1`，MIT 协议，仓库 `https://cnb.cool/supbose/rust/egui/ui-kit`。

它是**纯 library crate**：只提供可复用组件，不含可执行文件、不含演示程序。源码零使用 `eframe`，依赖里也已移除 `eframe`——这样下游不会被迫把 glow / glutin 后端带进自己的依赖树，宿主应用可以自由选择 glow、wgpu 等渲染后端。

设计上有三根支柱：

- **令牌化主题**：颜色、圆角、尺寸、字号、间距、动画时长全部收敛在 `src/kit/theme.rs` 的设计令牌里，组件代码不写死色值，换肤只改一处。
- **纯函数组件**：组件以 `fn(ui: &mut Ui, ...) -> Response` 为主，不持有业务状态；要写的值由调用方传 `&mut`，结果通过 `Response` 或返回枚举回传。
- **按需编译**：每个组件对应一个 Cargo feature，默认 `full` 全量引入，也可按业务只选需要的模块，减小编译与产物体积。

统一入口是 `kit` 模块，主题安装调用 `kit::install`。本文是总览，四类专题文章的入口见下表。

## 文档导航

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

| 分类 | 覆盖内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [ui-kit 文档中心](/projects/uikit/README.html) |
| 使用指南 | 引入 crate、安装主题字体、使用组件、按需编译 | [01 快速上手](/projects/uikit/guide/01-getting-started.html) |
| 参考手册 | 57 个组件分组、API 签名、feature 对照、令牌配置 | [01 组件与配置参考](/projects/uikit/reference/01-components-and-config.html) |
| 部署运维 | 库自身验证、下游集成检查、发布包内容 | [01 构建与发布](/projects/uikit/deploy/01-build-and-release.html) |
| 开发维护 | 架构与模块组织、令牌主题、图标字体方案、已知边界 | [01 架构与模块](/projects/uikit/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/uikit/license/PROJECT_NOTICE.html) |

## 整体架构

```text
下游 egui 应用（宿主决定 eframe 后端：glow / wgpu）
        │
        │ Cargo 依赖 egui-ui-kit（默认 full / 按需 feature）
        ▼
┌─────────────────────────────────────────────┐
│  egui_ui_kit::kit（统一入口）               │
│  ├─ theme        令牌 Tokens + install()    │  ← 始终编译
│  ├─ foundation   fonts / icon / season …    │  ← feature 门控
│  ├─ basic        button / card / container… │
│  ├─ forms        input / select / form …    │
│  ├─ data         table / tree / pagination… │
│  ├─ overlay      modal / drawer / dropdown… │
│  └─ feedback     message / spin / toast     │
└─────────────────────────────────────────────┘
        │  只依赖 egui 0.37 + egui_extras(svg)
        ▼
egui Context（令牌存在 ctx 数据里，Tokens::store 即时生效）
```

分层职责：宿主应用负责窗口、事件循环和渲染后端；`kit::theme` 提供设计令牌并把明暗两套样式写进 `egui::Context`；其余 57 个组件模块是纯函数，从 `&mut Ui` 绘制、返回结果，不碰宿主的窗口生命周期。数据没有落盘、没有网络请求——组件是完全无副作用的 UI 层。默认零外部服务依赖，唯一的运行时资源是内嵌的三字重 HarmonyOS Sans SC 字体与 26 枚 PUA 图标字体。

## 部署方式速览

ui-kit 是库，不存在服务端部署；这里的「方式」指下游集成的引入途径。

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · crates.io 版本</div>
    <div class="value"><code>egui-ui-kit = "0.0.3"</code>，默认 full 全量组件</div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · Git 仓库</div>
    <div class="value"><code>{ git = "https://cnb.cool/supbose/rust/egui/ui-kit" }</code></div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · 本地路径</div>
    <div class="value"><code>{ path = "../ui-kit" }</code>，适合同仓库联调</div>
  </div>
  <div class="info-item">
    <div class="label">初始化要点</div>
    <div class="value">启动时各调用一次字体安装与 <code>kit::install(&cc.egui_ctx)</code></div>
  </div>
</div>

### 首次使用

1. 在下游 `Cargo.toml` 添加依赖（见上方三种方式），确认工具链 ≥ 1.99.1。
2. 在 `eframe::run_native` 的创建闭包里先装字体、再装主题：`kit::fonts::install(&cc.egui_ctx)` → `kit::install(&cc.egui_ctx)`。
3. 实现 `eframe::App::ui`（0.37 入口是 `ui` 而非 `update`），把 `CentralPanel::default().show(...)` 放在最后。
4. 在闭包内调用组件，例如 `kit::button::button(ui, Kind::Primary, "保存")`。
5. 需要 `Context`（弹窗 / Toast / `request_repaint`）时先 `let ctx = ui.ctx().clone();`。
6. 跑 `cargo check` 验证；若要减小体积，改用按需 feature 并逐个验证。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么依赖里没有 eframe？</h4>
    <p>本 crate 是纯组件库，源码零使用 eframe。保留 eframe + glow 会把 GL / glutin 后端带进下游依赖树，而下游可能刻意选 wgpu。移除后渲染后端完全由宿主决定，集成示例里的 eframe 需宿主自行声明。</p>
  </div>
  <div class="faq-item">
    <h4>为什么工具链要求 1.99.1 这么新？</h4>
    <p>edition 2024 + egui 0.37 换用了新的文本 / 字体整形栈（skrifa / harfrust），过旧工具链会编译失败。建议先 <code>rustup update stable</code> 再集成。</p>
  </div>
  <div class="faq-item">
    <h4>字体许可有什么要求？</h4>
    <p>内嵌 HarmonyOS Sans SC 采用华为自定义协议（非 MIT）：可随软件嵌入 / 再分发，但不得修改、不得单独销售、须保留版权声明与协议全文，且授权可被撤销。商用前请评估合规风险，详见<a href="/projects/uikit/dev/02-known-limits.html">已知边界与 FAQ</a>。</p>
  </div>
  <div class="faq-item">
    <h4>一个应用要装几次主题？</h4>
    <p>只做一次，在创建 <code>Context</code> 的闭包里装。<code>install()</code> 会按背景亮度自动 set_theme，并用 <code>all_styles_mut</code> 同时写入明暗两套样式；运行时换肤改用 <code>Tokens::store(ctx)</code>，无需重复 install。</p>
  </div>
</div>
