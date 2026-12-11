---
layout: DocLayout
sidebar: false
title: '快速上手'
tagline: '引入 crate、安装主题字体、使用组件与按需编译，含前置条件与验证'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
stack: 'Rust + egui 0.37'
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

ui-kit 作为库在下游项目中引入使用。统一入口是 `kit` 模块，主题安装调用 `kit::install`；渲染后端（glow / wgpu）由宿主应用决定，本库不提供可执行文件。本篇按真实集成顺序走一遍：先备工具链与依赖，再在启动时装字体和主题，然后在 `App::ui` 里调用组件，最后说明按需编译与验证。组件全集与精确签名见[组件与配置参考](/projects/uikit/reference/01-components-and-config.html)。

## 核心特性

- **纯函数组件**：`fn(ui: &mut Ui, ...) -> Response` 为主，不持有业务状态；要写的值由调用方传 `&mut`。
- **令牌化主题**：颜色、圆角、尺寸、字号、间距集中在 `theme`，换肤只改令牌，组件代码零改动。
- **按需编译**：57 个原子 feature 与组件模块同名，`theme` 与 `kit::install` 无 feature 门控、始终编译。
- **零 eframe 依赖**：源码与依赖树都不含 eframe，宿主自由选渲染后端。
- **三套图标方案**：painter 自绘 `icon`、编译期 SVG `svg_icon`、PUA 字体图标 `font_icon`，按需取用。

## 使用场景

- **标准 egui 应用**：用 eframe 起窗口，全量引入组件，适合快速搭原型。
- **体积敏感的下游**：关闭 `default-features`，只声明实际用到的组件 feature。
- **需要品牌换肤**：运行时用 `Tokens::store(ctx)` 切换，或选 `ThemePreset` / `season` 节气主题。
- **已有渲染栈**：宿主已用 wgpu 等后端，只需组件库、不希望引入 glow。

## 快速上手

### 前置条件

| 用途 | 要求 | 说明 |
| --- | --- | --- |
| 编译下游 | Rust 工具链 ≥ 1.99.1 | Cargo.toml 声明 `rust-version = "1.99.1"`、edition 2024；egui 0.37 用新字体栈，旧工具链会失败 |
| 渲染后端 | 宿主自带（如 `eframe = "0.37"`） | 本库不含 eframe，需下游自行声明并初始化 glow / wgpu |
| 依赖版本 | egui / egui_extras 0.37 | 版本需与下游保持一致，避免两套 egui 类型不兼容 |

建议先执行 `rustup update stable` 确认工具链。

### 1. 添加依赖

```toml
# Cargo.toml —— crate 名 egui_ui_kit（下划线），依赖名 egui-ui-kit（连字符）
[dependencies]
egui-ui-kit = "0.0.3"        # crates.io 版本；默认 full 全量组件
eframe = "0.37"              # 渲染后端由宿主自带，本库不提供
```

也可按仓库或本地路径引入，适合跟仓库联调：

```toml
egui-ui-kit = { git = "https://cnb.cool/supbose/rust/egui/ui-kit" }
# 或
egui-ui-kit = { path = "../ui-kit" }
```

### 2. 启动时安装字体与主题（只做一次）

`install()` 读取当前 `Tokens`，按背景亮度自动 `set_theme(Dark/Light)`，再用 `ctx.all_styles_mut(...)` 同时写入明暗两套样式——0.37 的 `Options` 分开保存两套 style，只改当前那套在切系统主题时会掉回默认配色。

```rust
use egui_ui_kit::kit;

eframe::run_native(
    "my-app",
    options,
    Box::new(|cc| {
        // 先装内嵌字体（幂等：内嵌 → 磁盘 fonts/ → 系统字体 三级回退）
        kit::fonts::install(&cc.egui_ctx);
        // 再装主题令牌与全局样式、控件四态
        kit::install(&cc.egui_ctx);
        Ok(Box::new(App::default()))
    }),
);
```

若要用项目自带的字体字节，改用 `install_embedded`：

```rust
kit::fonts::install_embedded(
    &cc.egui_ctx,
    &kit::fonts::EmbeddedFonts {
        regular: include_bytes!("../assets/font/HarmonyOSSansSC-Regular.ttf"),
        medium:  include_bytes!("../assets/font/HarmonyOSSansSC-Medium.ttf"),
        bold:    include_bytes!("../assets/font/HarmonyOSSansSC-Bold.ttf"),
    },
);
```

PUA 图标字体是独立的一套（26 枚，U+E800 起），要用 `font_icon` 时单独安装：

```rust
kit::font_icon::install(&cc.egui_ctx, include_bytes!("../assets/font/ui-icons.ttf"));
```

### 3. 实现 App::ui（0.37 入口是 ui）

```rust
impl eframe::App for App {
    fn ui(&mut self, ui: &mut egui::Ui, _frame: &mut eframe::Frame) {
        egui::Panel::top("header").show(ui, |ui| { ui.label("顶栏"); });
        egui::Panel::left("nav").show(ui, |ui| { ui.label("侧栏"); });
        egui::CentralPanel::default().show(ui, |ui| { /* 组件放这里 */ });
        // CentralPanel 必须最后
    }
}
```

需要 `ctx`（弹窗、Toast、`request_repaint`）时先克隆，不要直接持有 `&mut Ui` 里的引用：

```rust
let ctx = ui.ctx().clone(); // Context 内部是 Arc<RwLock<_>>，clone 很便宜
```

### 4. 调用组件

```rust
use egui_ui_kit::kit::{button::{button, Kind}, card, input, tabs, toast};

// 按钮：自动宽度，点击返回 Response
if button(ui, Kind::Primary, "保存").clicked() { save(); }

// 卡片：闭包返回什么，card 就返回什么
let n = card::card(ui, |ui| { ui.label("内容"); 42 });

// 表单：field 带标签，switch_row 左文右开关
input::field(ui, "项目名称", |ui| input::text_field(ui, &mut name, "请输入"));
input::switch_row(ui, "桌面通知", "任务结束时弹出提示", &mut notify);

// 页签：选中项变化返回 true
if tabs::tabs(ui, &mut tab, &["全部", "进行中", "已完成"]) { reload(tab); }

// Toast：右下角浮层
toast::toast_msg(&ctx, "kit_toast", "已保存", true);
```

### 5. 按需编译（可选）

默认 `full` 全量引入。只想用部分组件时关闭默认 feature，模块间内部依赖会自动补齐：

```toml
[dependencies]
egui-ui-kit = { version = "0.0.3", default-features = false, features = ["button", "input", "tabs", "toast"] }
```

例如 `cascader` 会自动带 `popconfirm`、`pagination` 自动带 `select`、`virtual_list` 自动带 `virtual_table`，无需手动点名完整依赖链。`theme` 与 `kit::install` 任何组合下都可用。

### 验证

```bash
# 下游项目根目录：确认依赖与 API 可用
cargo check

# 单 feature 独立验证（在 ui-kit 仓库根目录）
cargo check --lib --no-default-features --features button
```

运行起来后的冒烟点：窗口能显示 → 按钮可点击且有悬停/按压反馈 → 输入框能键入 → 页签切换会触发重载 → Toast 能弹出。任一步不对，先看[注意事项](#注意事项)的排查表。

## 配置

ui-kit 无运行时配置文件；「配置」= Cargo feature 选择 + 设计令牌。令牌表与 feature 对照见[组件与配置参考](/projects/uikit/reference/01-components-and-config.html)。常用入口清单：

| 项 | 默认 | 说明 |
| --- | --- | --- |
| Cargo feature | `full` | 全量组件；`default-features = false` 后可只选原子 feature |
| 主题 | `ThemePreset::Classic`（默认令牌） | `Tokens::store(ctx)` 运行时切换，无需重装 install |
| 字体 | 内嵌 HarmonyOS Sans SC 三字重 | 缺失时回退磁盘 `fonts/` → 系统字体 |
| 渲染后端 | 由宿主决定 | 本库不绑定 glow / wgpu |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 编译报 edition / MSRV 错 | `rustc --version` 是否 ≥ 1.99.1 | egui 0.37 新字体栈需要新工具链，先 `rustup update stable` |
| 出现两套 egui 类型不兼容 | 下游与库的 egui 版本是否都为 0.37 | 版本须一致，避免依赖解析出两个 egui |
| 编译失败说找不到组件模块 | feature 声明是否包含该组件 | 关闭默认 feature 后需逐个声明；内部依赖会自动补 |
| 主题切系统深色后掉回默认色 | `install()` 是否被重复调用或只改了一套样式 | `install()` 用 `all_styles_mut` 写两套；运行时换肤用 `Tokens::store(ctx)` |
| 弹窗 / Toast 编译期借不到 ctx | 是否在 `&mut Ui` 闭包里直接取 ctx | 先 `let ctx = ui.ctx().clone();` 再传给弹窗 / Toast |
| 打包后字体没生效 | 内嵌字体字节是否可用、磁盘 `fonts/` 是否存在 | 走「内嵌 → 磁盘 → 系统」三级回退，均缺失时用系统字体 |

<div class="faq">
  <div class="faq-item">
    <h4>为什么 0.37 的 App 入口是 ui 而不是 update？</h4>
    <p>egui / eframe 0.37 调整了 App trait，面板从 <code>ui</code> 切而不是从 <code>ctx</code>；<code>CentralPanel</code> 必须最后调用，否则会盖住已绘制的面板。</p>
  </div>
  <div class="faq-item">
    <h4>install() 和 Tokens::store() 分工是什么？</h4>
    <p><code>install()</code> 在创建 Context 时调用一次，装令牌 + 全局样式 + 控件四态；<code>Tokens::store(ctx)</code> 用于运行时即时换肤，两者不冲突。</p>
  </div>
  <div class="faq-item">
    <h4>集成测试为什么没跑？</h4>
    <p><code>container_layout</code>、<code>interaction</code> 两个集成测试在 Cargo.toml 声明 <code>required-features = ["full"]</code>；关闭默认 feature 时 Cargo 会自动跳过它们。</p>
  </div>
</div>

更多细节见[组件与配置参考](/projects/uikit/reference/01-components-and-config.html)与[已知边界与 FAQ](/projects/uikit/dev/02-known-limits.html)。
