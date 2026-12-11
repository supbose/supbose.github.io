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

ui-kit（crate `egui-ui-kit`，当前版本 **0.0.3**，edition 2024，MIT 协议）是一套基于 **egui 0.37** 的独立 UI 组件库，供 Rust 开发者在自己的 egui 应用中复用。它是纯 library crate（lib 名 `egui_ui_kit`），只提供可复用组件，不含可执行文件与演示程序；依赖里**已移除 eframe**——本 crate 源码零使用 eframe，渲染后端（glow / wgpu）完全由宿主应用决定。

设计核心是**令牌化主题 + 纯函数组件 + 按需编译**：颜色、圆角、尺寸全部收敛在 `theme` 模块的设计令牌里，换肤只改一处；每个组件对应独立的 Cargo feature，默认全量引入（`full`），也可按业务只选需要的模块。统一入口为 `kit` 模块，主题安装调用 `kit::install`。

整套文档按使用场景拆成四类，另设文档中心做总索引。每一篇都可以单独阅读，跨篇引用使用站内链接。

## 文档导航

| 类别 | 内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引 | [ui-kit 文档中心](/projects/uikit/README.html) |
| 使用指南 | 引入组件库、按需编译、换肤 | [01 快速上手](/projects/uikit/guide/01-getting-started.html) |
| 参考手册 | 组件清单、feature、主题 API | [01 组件与配置参考](/projects/uikit/reference/01-components-and-config.html) |
| 部署运维 | 版本发布与集成验证 | [01 构建与发布](/projects/uikit/deploy/01-build-and-release.html) |
| 开发维护 | 架构、工具链、已知边界 | [01 架构与模块](/projects/uikit/dev/01-architecture.html) |

## 注意事项

::: warning 字体许可
内嵌 HarmonyOS Sans SC 采用华为自定义协议（非 MIT）：可随软件嵌入 / 再分发，但不得修改、不得单独销售、须保留版权声明与协议全文，且授权可被撤销，商用前请评估合规风险。
:::
