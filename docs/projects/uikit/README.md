---
layout: DocLayout
sidebar: false
title: 'ui-kit 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/uikit/'
icon: /icons/uikit.svg
---

[← 返回 ui-kit](/projects/uikit/)

## 介绍

ui-kit 是基于 egui 0.37 的独立 UI 组件库：57 个组件模块分 6 组、令牌化主题、按需编译，无可执行文件与演示程序。本页按四类组织全部 6 篇文档，每篇可单独阅读。集成方通常只看使用指南与参考手册，维护方再看部署运维与开发维护两类。

- 当前版本：`0.0.3`（以 `Cargo.toml` 为准），MIT 协议（内嵌字体另有独立协议）
- 工具链：edition 2024，`rust-version = 1.99.1`，egui 0.37 / egui_extras 0.37
- 依赖里已移除 eframe，宿主应用自带渲染后端（glow / wgpu）
- 统一入口：`kit` 模块；主题安装：`kit::install(&egui_ctx)`

## 文档分类

### 使用指南

面向下游集成方，从引入 crate 到换肤、按需编译，按实际操作顺序展开。

| 文档 | 内容 |
| --- | --- |
| [01 快速上手](/projects/uikit/guide/01-getting-started.html) | 工具链与依赖、字体与主题安装、0.37 的 App 入口、组件调用、按需编译、验证与常见报错 |

### 参考手册

面向集成方与二次开发者，给组件清单、API 签名、feature 对照与令牌配置，用于精确查参数。

| 文档 | 内容 |
| --- | --- |
| [01 组件与配置参考](/projects/uikit/reference/01-components-and-config.html) | 57 个模块六组清单、常用 API 签名、Tokens 令牌表、feature 依赖关系、字体与图标配置 |

### 部署运维

ui-kit 是纯库，这类覆盖库自身的验证命令、下游集成检查与发布包内容。

| 文档 | 内容 |
| --- | --- |
| [01 构建与发布](/projects/uikit/deploy/01-build-and-release.html) | fmt/clippy/test/check 验证、单 feature 验证、下游集成检查清单、发布包内容与许可 |

### 开发维护

面向库维护者，讲架构组织、令牌与图标字体方案，以及已知边界与 FAQ。

| 文档 | 内容 |
| --- | --- |
| [01 架构与模块](/projects/uikit/dev/01-architecture.html) | crate 结构、模块组织、主题系统、图标三方案、字体三级回退、调用链路 |
| [02 已知边界与FAQ](/projects/uikit/dev/02-known-limits.html) | 工具链、无障碍、Toast、字体许可、feature 编译等边界与排障 |

### 开源协议

许可协议、版权归属与使用边界；协议名与原文地址按真实 LICENSE 取证。

| 文档 | 内容 |
| --- | --- |
| [开源协议与声明](/projects/uikit/license/PROJECT_NOTICE.html) | 采用的许可协议、版权归属、使用与分发边界、协议原文链接 |

## 推荐阅读路径

- **第一次集成**：[快速上手](/projects/uikit/guide/01-getting-started.html) → [组件与配置参考](/projects/uikit/reference/01-components-and-config.html)，先跑通一个按钮再逐项查组件。
- **按业务裁剪体积**：[快速上手·按需编译](/projects/uikit/guide/01-getting-started.html) → [组件与配置参考·feature 对照](/projects/uikit/reference/01-components-and-config.html)。
- **做主题 / 换肤**：[架构与模块·主题系统](/projects/uikit/dev/01-architecture.html) → [组件与配置参考·令牌表](/projects/uikit/reference/01-components-and-config.html)。
- **维护这个库**：[架构与模块](/projects/uikit/dev/01-architecture.html) → [构建与发布](/projects/uikit/deploy/01-build-and-release.html) → [已知边界与FAQ](/projects/uikit/dev/02-known-limits.html)。

## 文档约定

- 示例命令默认在**下游项目根目录**执行；涉及本库自身的验证命令会注明在 `ui-kit` 仓库根目录。
- 源码路径写成相对各自仓库根目录的形式（`src/kit/theme.rs`、`src/kit/mod.rs`），便于直接定位。
- 组件调用统一走 `egui_ui_kit::kit::*`，crate 名 `egui_ui_kit`（下划线），依赖名 `egui-ui-kit`（连字符）。
- 站内链接写真实 `.html` 路径（本站 `cleanUrls: false`）。
- 事实口径：版本取 `Cargo.toml`，组件清单取 `src/kit/mod.rs` 的 `pub mod` / `pub use`，令牌默认值取 `src/kit/theme.rs`，验证结果取 README「验证状态」（2026-11-22 基线）。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>文档与源码不一致时以哪个为准？</h4>
    <p>以源码为准。本套文档写的是 0.0.3 的实现；组件清单、API 签名、令牌默认值分别以 <code>src/kit/mod.rs</code>、各组件源码、<code>src/kit/theme.rs</code> 为真源，发现偏差优先核对源码。</p>
  </div>
  <div class="faq-item">
    <h4>为什么强调 .html 链接？</h4>
    <p>本站 VitePress 关闭了 cleanUrls，页面按真实文件路径生成；站内链接必须写成 <code>/projects/uikit/…</code> 形式，否则会 404。</p>
  </div>
</div>
