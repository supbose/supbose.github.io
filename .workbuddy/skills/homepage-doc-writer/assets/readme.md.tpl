---
layout: DocLayout
sidebar: false
title: '{{项目名}} 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/{{id}}/'
icon: /icons/{{id}}.svg
---

[← 返回 {{项目名}}](/projects/{{id}}/)

## 介绍

{{2–3 句说明项目是什么、核心能力、构建单元与运行方式。本页是全部文档的索引，按四类组织，共 {{N}} 篇；每篇可单独阅读，跨篇引用使用站内链接。}}

- 当前版本：`{{版本}}`（以 {{清单文件}} 为准）
- 运行时要求：{{版本要求}}
- 默认端口：{{各形态端口}}

## 文档分类

### 使用指南

{{面向使用者与管理员，从安装到日常操作。}}

| 文档 | 内容 |
| --- | --- |
| [01 {{标题}}](/projects/{{id}}/guide/01-{{slug}}.html) | {{覆盖内容}} |

### 参考手册

{{面向二次开发与排障，给接口、配置、数据与安全边界。}}

| 文档 | 内容 |
| --- | --- |
| [01 {{标题}}](/projects/{{id}}/reference/01-{{slug}}.html) | {{覆盖内容}} |

### 部署运维

{{从本机试跑到生产上线，以及升级、备份、回滚。}}

| 文档 | 内容 |
| --- | --- |
| [01 {{标题}}](/projects/{{id}}/deploy/01-{{slug}}.html) | {{覆盖内容}} |

### 开发维护

{{架构、构建、测试门禁与故障排查。}}

| 文档 | 内容 |
| --- | --- |
| [01 {{标题}}](/projects/{{id}}/dev/01-{{slug}}.html) | {{覆盖内容}} |

## 推荐阅读路径

- **第一次部署**：[安装与首次启动](/projects/{{id}}/guide/01-getting-started.html) → [部署方式](/projects/{{id}}/deploy/01-{{slug}}.html)
- **把产品用顺手**：{{指南类链接串联}}
- **改代码**：[架构](/projects/{{id}}/dev/01-architecture.html) → [构建](/projects/{{id}}/dev/02-{{slug}}.html)

## 文档约定

- 示例命令默认在**项目根目录**执行；涉及生产机时在注释里写明目录。
- 源码路径统一写成相对仓库根目录的形式，便于直接定位。
- 环境变量统一前缀：`{{PREFIX_}}`；完整清单见[配置项](/projects/{{id}}/reference/02-configuration.html)。
- 站内链接写真实 `.html` 路径（本站 `cleanUrls: false`）。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>文档与源码不一致时以哪个为准？</h4>
    <p>以源码为准。本套文档写的是当前 {{版本}} 的实现；发现偏差优先核对源码。</p>
  </div>
  <div class="faq-item">
    <h4>为什么要强调 <code>.html</code> 链接？</h4>
    <p>本站 VitePress 关闭了 cleanUrls，页面按真实文件路径生成；站内链接必须写成 <code>/projects/{{id}}/…</code> 这种形式，否则会 404。</p>
  </div>
</div>
