---
layout: DocLayout
sidebar: false
title: '{{中文名}} ({{缩写}})'
tagline: '{{一句话价值描述}}'
tags: [{{标签1}}, {{标签2}}, {{标签3}}]
icon: /icons/{{id}}.svg
iconBg: '{{按项目主色写渐变，如 linear-gradient(135deg, rgba(188,140,255,0.22), rgba(188,140,255,0.06))}}'
github: {{仓库地址}}
download: '{{下载地址或留空}}'
website: {{官网地址或留空}}
version: {{与 projects.js 一致的版本号}}
platform: '{{运行平台}}'
type: {{应用类型}}
stack: '{{技术栈}}'
---

<!-- 本模板只给骨架，所有数量提示都是最低起点。事实表采到的内容全部写进来，篇幅不限。 -->

## 项目定位

{{说明产品是什么、解决什么问题、适合谁用、与同类方案的区别。多个独立构建单元时用列表逐项列出名称、仓库地址、职责、是否独立部署、数据落在哪里；段落数不限。}}

## 文档导航

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

| 分类 | 覆盖内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [{{项目名}} 文档中心](/projects/{{id}}/README.html) |
| 使用指南 | {{范围}} | [{{首篇标题}}](/projects/{{id}}/guide/01-getting-started.html) |
| 参考手册 | {{范围}} | [{{首篇标题}}](/projects/{{id}}/reference/01-api.html) |
| 部署运维 | {{范围}} | [{{首篇标题}}](/projects/{{id}}/deploy/01-docker.html) |
| 开发维护 | {{范围}} | [{{首篇标题}}](/projects/{{id}}/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/{{id}}/license/PROJECT_NOTICE.html) |

## 整体架构

```
{{ASCII 结构图：调用方 → 服务 → 数据落点，标注默认地址与端口}}
```

{{逐层说明各部分职责、是否独立部署、数据存在哪、默认零外部依赖有哪些、请求/数据怎么流经各层。分层多时拆成多段，不要压缩成一句。}}

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · {{推荐方式}}</div>
    <div class="value">{{一句操作要点 + 默认端口 / 目录}}</div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · {{次选方式}}</div>
    <div class="value">{{……}}</div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · {{源码方式}}</div>
    <div class="value">{{……}}</div>
  </div>
  <div class="info-item">
    <div class="label">初始账号</div>
    <div class="value">{{口令生成 / 存放位置 / 登录后改密}}</div>
  </div>
</div>

### 首次使用

{{按实际操作顺序列全步骤，每步给入口与验证方式；步骤多于 5 步时继续编号，不要合并。}}

1. {{部署完成后第一步}}
2. {{创建核心对象的步骤}}
3. {{对外访问 / 共享设置}}
4. {{导入或迁移}}
5. {{备份与回滚入口，附相关页链接}}
6. {{……更多实际步骤}}

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>{{常见误解或边界问题}}？</h4>
    <p>{{先给结论，再给原因；涉及安全与版本配套必须写清。}}</p>
  </div>
  <div class="faq-item">
    <h4>{{第二个问题}}？</h4>
    <p>{{……}}</p>
  </div>
  <div class="faq-item">
    <h4>{{第三个问题}}？</h4>
    <p>{{……}}</p>
  </div>
  <!-- 按事实表中的边界、限制、常见误解继续增加 faq-item，不要停在三条。 -->
</div>
