---
layout: DocLayout
sidebar: false
title: '快速上手'
tagline: '引入 crate、安装主题字体、使用组件与按需编译'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
stack: 'Rust + egui 0.37'
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

ui-kit 作为库在项目中引入并使用。统一入口是 `kit` 模块，主题安装调用 `kit::install`；渲染后端（glow / wgpu）由宿主应用决定。

## 核心特性

- 纯函数组件为主（`fn(ui: &mut Ui, ...) -> Response`），不持有业务状态
- 令牌化主题：换肤只改一处设计令牌
- 57 个原子 feature 与组件模块同名，`theme` 与 `kit::install` 无 feature 门控、始终编译

## 快速上手

### 引入依赖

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

### 安装与使用

```rust
use egui_ui_kit::kit;

// 1. 启动时安装内嵌字体与主题（只做一次）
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

## 配置

ui-kit 无运行时配置文件，主题即配置。详见[组件与配置参考](/projects/uikit/reference/01-components-and-config.html)。

## 注意事项

::: tip 取 ctx
需要 ctx 时（弹窗、Toast、request_repaint）先 `let ctx = ui.ctx().clone();`；Context 内部是 `Arc<RwLock<_>>`，clone 很便宜且不与 `&mut Ui` 冲突。
:::
