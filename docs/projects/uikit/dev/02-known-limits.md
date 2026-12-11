---
layout: DocLayout
sidebar: false
title: '已知边界与 FAQ'
tagline: '工具链、无障碍、Toast、字体许可、feature 编译等边界与排障'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
stack: 'Rust + egui 0.37'
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

本文汇总 ui-kit 的已知边界与常见问题，供集成方评估、维护者排查。每条都给出结论、原因和处理办法；使用流程见[快速上手](/projects/uikit/guide/01-getting-started.html)，参数细节见[组件与配置参考](/projects/uikit/reference/01-components-and-config.html)。

## 核心特性

- 边界集中在四类：工具链 / 无障碍、状态与浮层、字体许可、feature 编译。
- 交互级单元测试在 `src/kit/test_util.rs`：`pass_at` 支持时间注入验证动画，`pass_shapes` 支持绘制形状断言。

## 注意事项

### 排障表

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 编译报 edition / MSRV 错 | `rustc --version` | 需 ≥ 1.99.1；egui 0.37 新字体栈不支持旧工具链 |
| 找不到组件模块 | Cargo feature 声明 | 关闭默认 feature 后模块被 cfg 门控，需声明对应 feature |
| 主题切换没生效 | `Tokens::store(ctx)` 是否调用 | 静态常量仅作初始值，运行时变更必须 store |
| 图标显示方块 | 是否安装对应图标方案 | `font_icon` 需单独 install；`svg_icon` 需 `egui_extras` svg feature |
| Toast 只想显示多条 | 是否复用固定 Id | 固定 Id 只显示一条；堆叠需 `Vec<Toast>` + 独立 Id |
| 集成测试没跑 | 是否关闭默认 feature | 集成测试要求 `full`，非 full 组合下 Cargo 自动跳过 |

<div class="faq">
  <div class="faq-item">
    <h4>字体许可有什么要求？</h4>
    <p>内嵌 HarmonyOS Sans SC 采用华为自定义协议（非 MIT）：可随软件嵌入 / 再分发，但不得修改、不得单独销售、须保留版权声明与协议全文，且授权可被撤销。协议全文见 <code>assets/font/LICENSE.txt</code>，商用前请评估合规风险；本章节即为「显著声明」之一。</p>
  </div>
  <div class="faq-item">
    <h4>为什么依赖里没有 eframe？</h4>
    <p>本 crate 是纯组件库，源码零使用 eframe。移除后不再强制把 glow / glutin 带进下游依赖树，宿主应用可自由选 wgpu 等后端。</p>
  </div>
  <div class="faq-item">
    <h4>关闭默认 feature 要注意什么？</h4>
    <p>默认启用 <code>full</code>；<code>theme</code> 与 <code>kit::install</code> 始终编译、任何组合下都可用。集成测试声明 <code>required-features = ["full"]</code>，关闭默认 feature 时自动跳过。按需编译时确认所需 feature 均已声明，内部依赖会自动补齐。</p>
  </div>
  <div class="faq-item">
    <h4>无障碍支持到什么程度？</h4>
    <p>大多数组件含键盘焦点环与触摸热区，但 <code>toggle</code> 为纯自绘，不含键盘聚焦与无障碍节点。如需达标，改用 <code>ui.add(egui::Checkbox::without_text(on))</code> 再自绘轨道。</p>
  </div>
  <div class="faq-item">
    <h4>Toast 能同时显示多条吗？</h4>
    <p>不能。Toast 使用固定 Id，同一时刻只显示一条，新消息覆盖旧消息。需要堆叠时改用 <code>Vec&lt;Toast&gt;</code> 并为每条生成独立 Id。</p>
  </div>
  <div class="faq-item">
    <h4>工具链要求为什么这么新？</h4>
    <p>Cargo.toml 声明 <code>rust-version = "1.99.1"</code>、edition 2024；egui 0.37 换用新文本 / 字体整形栈（skrifa / harfrust），过旧工具链会编译失败。建议先 <code>rustup update stable</code>。</p>
  </div>
  <div class="faq-item">
    <h4>0.37 的 App 入口为什么是 ui？</h4>
    <p>egui / eframe 0.37 的 App trait 改为从 <code>ui</code> 切面板，而非从 <code>ctx</code>；<code>CentralPanel</code> 必须最后调用。需要 ctx 时先 <code>let ctx = ui.ctx().clone();</code>。</p>
  </div>
</div>

维护与发布流程见[构建与发布](/projects/uikit/deploy/01-build-and-release.html)。
