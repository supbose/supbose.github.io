---
layout: DocLayout
sidebar: false
title: '已知边界与 FAQ'
tagline: '工具链、无障碍、Toast、字体许可等已知限制'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
stack: 'Rust + egui 0.37'
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

本文汇总 ui-kit 的已知边界与常见问题，供集成方评估。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>字体许可有什么要求？</h4>
    <p>内嵌 HarmonyOS Sans SC 采用华为自定义协议（非 MIT）：可随软件嵌入 / 再分发，但不得修改、不得单独销售、须保留版权声明与协议全文，且授权可被撤销，商用前请评估合规风险。</p>
  </div>
  <div class="faq-item">
    <h4>为什么依赖里没有 eframe？</h4>
    <p>本 crate 是纯组件库，源码零使用 eframe；移除后不再强制把 glow/glutin 带进下游依赖树，宿主应用可自由选 wgpu 等后端。</p>
  </div>
  <div class="faq-item">
    <h4>关闭默认 feature 要注意什么？</h4>
    <p>默认启用 <code>full</code>；<code>theme</code> 与 <code>kit::install</code> 始终编译、任何组合下都可用。集成测试声明 <code>required-features = ["full"]</code>，关闭默认 feature 时自动跳过。</p>
  </div>
  <div class="faq-item">
    <h4>有哪些已知边界？</h4>
    <p>toggle 为纯自绘，不含键盘聚焦与无障碍节点（如需达标改用 <code>egui::Checkbox</code>）；Toast 同一时刻只显示一条（固定 Id），需要堆叠请用独立 Id 的 <code>Vec&lt;Toast&gt;</code>。</p>
  </div>
  <div class="faq-item">
    <h4>工具链要求？</h4>
    <p>Cargo.toml 声明 <code>rust-version = "1.99.1"</code>、edition 2024；egui 0.37 换用新文本 / 字体栈，过旧工具链会编译失败，建议 rustup update stable。</p>
  </div>
</div>
