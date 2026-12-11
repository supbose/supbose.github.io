---
layout: DocLayout
sidebar: false
title: '第三方依赖'
tagline: '{{项目名}}各构建单元的第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/{{id}}/'
icon: /icons/{{id}}.svg
---

<!-- 本模板只给骨架。`{{}}` 占位符中的数量提示都是起点，不是上限；每个单元的全部依赖逐条列全。 -->

本页汇总{{项目名}}各构建单元（{{如 FastAPI 后端 app/、TypeScript 前端 frontend/}}）的第三方依赖清单。版本口径：Python 依赖逐字取自 `requirements.txt` / `requirements-dev.txt` / `constraints.txt`，Node 依赖取自根 `package.json` 与锁文件；协议列为 SPDX 标识。表格列出每个单元的**全部**直接依赖，用途写具体职责（不写「工具库」），许可风险在表后单独说明。

## {{构建单元一（如 FastAPI 后端 app/）}}

#### 直接依赖（requirements.txt，固定版本）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| {{库名}} | {{版本}} | {{SPDX}} | {{具体用途，不写「工具库」}} |

#### 测试依赖（requirements-dev.txt，生产镜像不安装）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| {{库名}} | {{版本}} | {{SPDX}} | {{用途}} |

## {{构建单元二（如 TypeScript 前端 frontend/）}}

#### 运行时依赖（package.json）

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| {{库名}} | {{版本}} | {{SPDX}} | {{用途}} |

#### 构建 / 开发依赖

| 库 | 版本 | 协议 | 用途 |
| --- | --- | --- | --- |
| {{库名}} | {{版本}} | {{SPDX}} | {{用途}} |
