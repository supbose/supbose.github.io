---
title: 'ui-kit (egui)'
tagline: '基于 egui 的独立 UI 组件库，令牌化主题，52 个开箱即用组件'
tags: [组件库, Rust, egui]
icon: /icons/uikit.svg
iconBg: 'linear-gradient(135deg, rgba(121,192,255,0.22), rgba(121,192,255,0.06))'
github: https://cnb.cool/supbose/rust/egui/ui-kit
download: ''
website: ''
version: v0.0.1
platform: '跨平台（egui 支持的系统）'
type: Rust Library
stack: 'Rust + egui 0.37'
---

<ProjectHeader />

## 项目定位

ui-kit 是一套基于 **egui / eframe 0.37** 的独立 UI 组件库，供 Rust 开发者在自己的 egui 应用中复用。它是纯 library crate，只提供可复用组件，不含可执行文件与演示程序。

设计核心是令牌化主题 + 纯函数组件 + 按需编译：颜色、圆角、尺寸全部收敛在设计令牌里，换肤只改一处；每个组件对应独立的 Cargo feature，默认全量引入，也可按业务只选需要的模块。

## 背景与目标

立项背景：待补充。

目标是让业务侧只做数据映射、视觉细节全部收敛在组件库内，改版只改库、不动业务；同时统一 API 约定（默认入口 + *_styled 完整配置 + *Style builder），并把键盘焦点环、触摸热区、文本截断、对比度自适应等交互细节一次性做好。

## 主要功能

- 52 个组件分 6 组：foundation 基础、basic 展示、forms 表单、data 数据、overlay 浮层、feedback 反馈
- 令牌化主题与换肤：经典 / 提案预设 + 十二节气 × 明暗共 24 套组合（kit::season），可运行时切换并全局过渡
- 三套图标方案：painter 自绘 icon、编译期 SVG svg_icon、PUA 字体图标 font_icon
- 布局容器 Container：header / aside / main / footer 四区，按直接子元素推导排列方向
- 三字重内嵌 HarmonyOS Sans SC 字体，按「内嵌 → 磁盘 → 系统」三级回退
- 按需编译：每个组件对应一个 Cargo feature，theme 与 kit::install 始终编译

## 适用场景

- 在 egui / eframe 应用中快速搭建统一风格的界面，避免重复造轮子
- 需要换肤 / 多主题（含节气主题、明暗模式）的桌面工具
- 大数据量表格 / 列表展示（virtual_table、virtual_list 只构建视口行）
- 需要 modal / drawer / popconfirm / toast 等浮层与反馈组件的表单类应用
- 在意编译体积、只希望引入部分组件的工程

## 核心特点

- 组件以纯函数为主（fn(ui: &mut Ui, ...) -> Response），不持有业务状态；状态外置、结果经 Response 或返回值回传
- 统一 API 约定与尺寸四档，颜色 / 字号走令牌，组件代码不写死色值
- 键盘焦点环、触摸热区、文本截断、响应式布局与对比度自适应均已落地
- egui 0.37 的 App 入口是 ui 而非 ctx；install() 同时写入明暗两套样式，避免切系统主题时掉回默认配色
- 内置 26 枚 PUA 图标字体（U+E800 起），与自绘 / SVG 图标互补

## 使用前提

<div class="info-grid">
  <div class="info-item">
    <div class="label">Rust 工具链</div>
    <div class="value">MSRV 1.99.1，建议 rustup update stable；egui 0.37 换用新文本 / 字体栈，过旧工具链会编译失败</div>
  </div>
  <div class="info-item">
    <div class="label">依赖版本</div>
    <div class="value">egui / eframe / egui_extras（仅 svg 特性）均锁在 0.37；crate 名 egui_ui_kit，统一入口为 kit 模块</div>
  </div>
  <div class="info-item">
    <div class="label">引入方式</div>
    <div class="value">crates.io 版本、git 仓库或本地 path 依赖均可</div>
  </div>
  <div class="info-item">
    <div class="label">集成测试</div>
    <div class="value">要求 full feature；关闭默认 feature 时 Cargo 自动跳过集成测试</div>
  </div>
</div>

## 基本操作步骤

1. 在 Cargo.toml 添加依赖：egui-ui-kit = "0.0.1"（按需可用 git / path 引入）
2. 在 CreationContext 中先安装内嵌字体，再调用 kit::install(&cc.egui_ctx) 安装主题
3. 实现 App::ui，用 egui::Panel / CentralPanel 布局（CentralPanel 必须最后）
4. 调用组件：button / card::card / input::field / tabs::tabs / toast::toast_msg 等
5. 需要换肤时用 Tokens::store(ctx) 即时生效，或选 ThemePreset / season::ThemeSelection

```rust
use egui_ui_kit::kit::{button::{button, Kind}, card, input, tabs, toast};

if button(ui, Kind::Primary, "保存").clicked() { save(); }
let n = card::card(ui, |ui| { ui.label("内容"); 42 });
input::field(ui, "项目名称", |ui| input::text_field(ui, &mut name, "请输入"));
if tabs::tabs(ui, &mut tab, &["全部", "进行中", "已完成"]) { reload(tab); }
toast::toast_msg(&ctx, "kit_toast", "已保存", true);
```

## 使用方法（集成方）

ui-kit 本体是纯 Rust 组件库（基于 egui / eframe 0.37），无独立可执行程序，通过 Cargo 依赖引入：

1. 在项目的 `Cargo.toml` 添加 ui-kit 依赖（本地路径或仓库地址）
2. 应用启动时安装 ui-kit 主题，统一设计令牌（颜色、圆角、字体等）
3. 在 `App::ui` 渲染入口中按需调用组件，支持按需编译、只链接用到的部分

具体组件清单与调用示例以仓库 README 与源码文档注释为准。

### 集成示例

```toml
# Cargo.toml —— crate 名 egui_ui_kit，统一入口 kit 模块
[dependencies]
egui-ui-kit = "0.0.1"
# 或 git = "https://cnb.cool/supbose/rust/egui-ui-kit" / path = "../egui-ui-kit"
```

```rust
// 1. 启动时安装主题（只做一次）
eframe::run_native("my-app", options, Box::new(|cc| {
    kit::install(&cc.egui_ctx);          // 令牌 + 全局样式 + 控件四态
    Ok(Box::new(App::default()))
}));

// 2. 0.37 的入口是 App::ui，CentralPanel 必须最后
impl eframe::App for App {
    fn ui(&mut self, ui: &mut egui::Ui, _frame: &mut eframe::Frame) {
        egui::CentralPanel::default().show(ui, |ui| {
            use egui_ui_kit::kit::{button::{button, Kind}, card, input, tabs, toast};
            if button(ui, Kind::Primary, "保存").clicked() { /* ... */ }
            input::switch_row(ui, "桌面通知", "任务结束时弹出提示", &mut notify);
            if tabs::tabs(ui, &mut tab, &["全部", "进行中", "已完成"]) { /* ... */ }
        });
    }
}
```

主题换肤只改 `src/kit/theme.rs` 的令牌；内置十二节气 × 明暗共 24 套预设（`kit::season`）可运行时切换。按需编译：每个组件对应一个 Cargo feature，默认 `full`。

## 典型应用示例

场景一：超大表格——用 `table_virtual(ui, &columns, total_rows, viewport_h, ...)` 只构建视口行，10 万行与 100 行成本相当。

场景二：运行时换肤——用 `Tokens::store(ctx)` 即时切换主题，或选用十二节气 × 明暗组合；由于 install() 已同时写入明暗两套样式，切换系统主题也不会掉回默认配色。

场景三：按需编译——关闭默认 feature 后只声明 `features = ["button", "input", "table"]`，组件间内部依赖已在 Cargo.toml 声明（如 virtual_list 自动带 virtual_table），无需手动点名。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>字体许可有什么要求？</h4>
    <p>内嵌 HarmonyOS Sans SC 采用华为自定义协议（非 MIT）：可随软件嵌入 / 再分发，但不得修改、不得单独销售、须保留版权声明与协议全文，且授权可被撤销，商用前请评估合规风险。</p>
  </div>
  <div class="faq-item">
    <h4>关闭默认 feature 要注意什么？</h4>
    <p>默认启用 full；theme 与 kit::install 始终编译、任何组合下都可用，但集成测试要求 full（关闭后自动跳过）。单 feature 可用 cargo check --lib --no-default-features --features button 验证。</p>
  </div>
  <div class="faq-item">
    <h4>有哪些已知边界？</h4>
    <p>toggle 为纯自绘，不含键盘聚焦与无障碍节点（如需达标改用 egui::Checkbox）；Toast 同一时刻只显示一条（固定 Id），需要堆叠请用独立 Id 的 Vec&lt;Toast&gt;。</p>
  </div>
  <div class="faq-item">
    <h4>如何验证？</h4>
    <p>可复验命令：cargo fmt --all -- --check &amp;&amp; cargo clippy --all-targets -- -D warnings &amp;&amp; cargo test。基线（2026-11-22）全部通过，clippy 0 告警。</p>
  </div>
</div>

<p class="tip tip-uikit">⚠️ 需要 ctx 时（弹窗、Toast、request_repaint）先 <code>let ctx = ui.ctx().clone();</code>；Context 内部是 Arc&lt;RwLock&lt;_&gt;&gt;，clone 很便宜且不与 &amp;mut Ui 冲突。</p>
