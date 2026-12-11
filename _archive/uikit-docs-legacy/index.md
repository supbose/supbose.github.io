---
layout: DocLayout
sidebar: false
title: 'ui-kit (egui)'
tagline: '基于 egui 的独立 UI 组件库，令牌化主题，57 个按需编译组件模块'
tags: [组件库, Rust, egui]
icon: /icons/uikit.svg
iconBg: 'linear-gradient(135deg, rgba(121,192,255,0.22), rgba(121,192,255,0.06))'
github: https://cnb.cool/supbose/rust/egui/ui-kit
download: ''
website: ''
version: v0.0.3
platform: '跨平台（egui 支持的系统）'
type: Rust Library
stack: 'Rust + egui 0.37'
---

## 介绍

ui-kit（crate `egui-ui-kit`，当前版本 **0.0.3**，edition 2024，MIT 协议）是一套基于 **egui 0.37** 的独立 UI 组件库，供 Rust 开发者在自己的 egui 应用中复用。它是纯 library crate（lib 名 `egui_ui_kit`），只提供可复用组件，不含可执行文件与演示程序；依赖里**已移除 eframe**——本 crate 源码零使用 eframe，避免把 GL/glutin 后端带进下游产物依赖树，渲染后端（glow / wgpu）完全由宿主应用决定。

设计核心是**令牌化主题 + 纯函数组件 + 按需编译**：颜色、圆角、尺寸全部收敛在 `theme` 模块的设计令牌里，换肤只改一处；每个组件对应独立的 Cargo feature，默认全量引入（`full`），也可按业务只选需要的模块。统一入口为 `kit` 模块，主题安装调用 `kit::install`。

## 核心特性

- **57 个组件模块分 6 组**（每组对应一个 Cargo feature，`full` 为全量集合）：
  - foundation（6）：fonts 字体、icon 自绘图标、font_icon PUA 字体图标、svg_icon 编译期 SVG 图标、season 节气主题、space 间距布局
  - basic（20）：alert / avatar / background / badge / breadcrumb / button / card / collapse / container / descriptions / divider / empty / log_card / result / status_dot / tag / text / tabs / timeline / titlebar
  - forms（12）：cascader / checkbox / date_picker / form / input / input_number / input_otp / radio / rate / select / slider / transfer
  - data（10）：list / menu / pagination / progress / skeleton / steps / table / tree / virtual_list / virtual_table
  - overlay（6）：backtop / drawer / dropdown / modal / popconfirm / tooltip
  - feedback（3）：message / spin / toast
- **令牌化主题与换肤** — 经典 / 提案预设（`ThemePreset`）+ 十二节气 × 明暗共 24 套组合（`kit::season`），`Tokens::store(ctx)` 运行时切换并全局过渡
- **三套图标方案** — painter 自绘 icon、编译期 SVG svg_icon、PUA 字体图标 font_icon（26 枚，U+E800 起）
- **布局容器 Container** — header / aside / main / footer 四区，按直接子元素推导排列方向
- **内嵌字体三级回退** — HarmonyOS Sans SC 三字重（Regular / Medium / Bold）内嵌优先，缺失时回退磁盘字体目录，再回退系统字体
- **按需编译** — 57 个原子 feature 与组件模块同名，模块间内部依赖已在 Cargo.toml 显式声明（如 `virtual_list` 自动带 `virtual_table`）；`theme` 与 `kit::install` 无 feature 门控、始终编译
- **交互细节内建** — 键盘焦点环、触摸热区、文本截断、对比度自适应（WCAG 实算）均已落地；组件以纯函数为主（`fn(ui: &mut Ui, ...) -> Response`），不持有业务状态

## 使用场景

- 在 egui / eframe 应用中快速搭建统一风格的界面，避免重复造轮子
- 需要换肤 / 多主题（含节气主题、明暗模式）的桌面工具
- 大数据量表格 / 列表展示（`table_virtual`、`list_virtual` 只构建视口行）
- 需要 modal / drawer / popconfirm / toast 等浮层与反馈组件的表单类应用
- 在意编译体积、只希望引入部分组件的工程

## 快速上手

ui-kit 作为库在项目中引入并使用：

```toml
# Cargo.toml —— crate 名 egui_ui_kit，统一入口 kit 模块
[dependencies]
egui-ui-kit = "0.0.3"        # 或 path = "../ui-kit" / git 仓库地址
eframe = "0.37"              # 渲染后端由宿主应用自带
```

按需编译：关闭默认 feature 后只声明需要的模块（内部依赖自动补齐）：

```toml
[dependencies]
egui-ui-kit = { version = "0.0.3", default-features = false, features = ["button", "input", "tabs", "toast"] }
```

```rust
use egui_ui_kit::kit;

// 1. 启动时安装内嵌字体与主题（只做一次；install 同时写入明暗两套样式，
//    切系统主题不会掉回默认配色）
eframe::run_native("my-app", options, Box::new(|cc| {
    kit::fonts::install(&cc.egui_ctx);
    kit::install(&cc.egui_ctx);
    Ok(Box::new(App::default()))
}));

// 2. 0.37 的 App 入口是 ui 而非 ctx；CentralPanel 必须最后
impl eframe::App for App {
    fn ui(&mut self, ui: &mut egui::Ui, _frame: &mut eframe::Frame) {
        egui::CentralPanel::default().show(ui, |ui| {
            use egui_ui_kit::kit::{button::{button, Kind}, card, input, tabs, toast};
            if button(ui, Kind::Primary, "保存").clicked() { /* ... */ }
            let n = card::card(ui, |ui| { ui.label("内容"); 42 });
            input::field(ui, "项目名称", |ui| input::text_field(ui, &mut name, "请输入"));
            if tabs::tabs(ui, &mut tab, &["全部", "进行中", "已完成"]) { /* ... */ }
            toast::toast(ui.ctx(), "kit_toast", "已保存", true);
        });
    }
}
```

**库自身的验证命令**：

```bash
cargo fmt --all -- --check
cargo clippy --all-targets -- -D warnings
cargo test                                        # 集成测试要求 full feature
cargo check --lib --no-default-features --features button   # 单 feature 按需编译验证
```

## 配置

ui-kit 无运行时配置文件，主题即配置：

- **换肤**：改 `src/kit/theme.rs` 的设计令牌（`Tokens`），或运行时 `Tokens::store(ctx)` 即时生效；可选 `ThemePreset` 预设或 `season::ThemeSelection`（十二节气 × `SeasonShade` 明暗）
- **字体**：内嵌 HarmonyOS Sans SC 三 TTF（Regular / Medium / Bold）；内嵌字节不可用时按「exe 同级 `fonts/` 磁盘目录 → 系统字体」顺序兜底
- **图标**：`FontIconName` 26 枚语义图标按顺序映射 U+E800 起的 PUA 码位，与字体 cmap 一致（生成工具在 `fontgen/`，已 exclude 不进发布包）

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/uikit/deps.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>字体许可有什么要求？</h4>
    <p>内嵌 HarmonyOS Sans SC 采用华为自定义协议（非 MIT）：可随软件嵌入 / 再分发，但不得修改、不得单独销售、须保留版权声明与协议全文，且授权可被撤销，商用前请评估合规风险。</p>
  </div>
  <div class="faq-item">
    <h4>为什么依赖里没有 eframe？</h4>
    <p>本 crate 是纯组件库，源码零使用 eframe；移除后不再强制把 glow/glutin 带进下游依赖树，宿主应用可自由选 wgpu 等后端。上方集成示例中的 eframe 由宿主自行声明。</p>
  </div>
  <div class="faq-item">
    <h4>关闭默认 feature 要注意什么？</h4>
    <p>默认启用 <code>full</code>；<code>theme</code> 与 <code>kit::install</code> 始终编译、任何组合下都可用。集成测试（container_layout、interaction）在 Cargo.toml 里声明 <code>required-features = ["full"]</code>，关闭默认 feature 时 Cargo 自动跳过。</p>
  </div>
  <div class="faq-item">
    <h4>有哪些已知边界？</h4>
    <p>toggle 为纯自绘，不含键盘聚焦与无障碍节点（如需达标改用 <code>egui::Checkbox</code>）；Toast 同一时刻只显示一条（固定 Id），需要堆叠请用独立 Id 的 Vec&lt;Toast&gt;。</p>
  </div>
  <div class="faq-item">
    <h4>工具链要求？</h4>
    <p>Cargo.toml 声明 <code>rust-version = "1.99.1"</code>、edition 2024；egui 0.37 换用新文本 / 字体栈，过旧工具链会编译失败，建议 rustup update stable。</p>
  </div>
</div>

<p class="tip tip-uikit">⚠️ 需要 ctx 时（弹窗、Toast、request_repaint）先 <code>let ctx = ui.ctx().clone();</code>；Context 内部是 Arc&lt;RwLock&lt;_&gt;&gt;，clone 很便宜且不与 &amp;mut Ui 冲突。</p>
