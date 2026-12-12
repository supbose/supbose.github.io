---
layout: DocLayout
sidebar: false
title: '01 组件 API 参考'
tagline: 'Props/Events/Slots 类型约定、插件注册、命名规则与查询方式'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'TypeScript + Vue 3'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

Qsw UI 的组件 API 以 TypeScript 类型为权威：每个组件目录有 `types.ts` 定义 Props/Events/相关联合类型，组件根 `src/index.ts` 把它们从包根统一导出。本篇给出 API 的整体约定、类型导出规则、`QswUI` 插件用法与三种精确查询方式；42 个组件的能力清单见[组件使用](/projects/qswui/guide/02-using-components.html)。

组件 API 的确切字段不在本文逐个罗列——它们随组件迭代变化，硬编码进文档会失真。取而代之的是三条权威通道：包根导出的 `*Props` 类型、docs-new 的组件页 API 表、MCP `get_component_api` 工具。本篇讲清如何用这三条通道拿到准确 API。

## 核心特性

- **类型即文档** — 每个组件的 Props/Events/Slots 由 `types.ts` 定义，构建时产出 `.d.ts`，IDE 可直接补全与校验。
- **包根统一导出** — `src/index.ts` 逐个 `export type { AlertProps, AlertType, ... }`，无需深入组件目录 import。
- **插件全量注册** — `QswUI` Plugin 的 `install(app)` 遍历 `components` 数组注册全部组件。
- **模糊名称匹配** — MCP `get_component_api` 接受 `Button` / `button` / `QswButton` / `chat-bubble` 写法（loader 的 `findComponent` 统一转 PascalCase/kebab 匹配）。
- **源码直读** — `get_component_api` 从 `types.ts` 提取类型定义、`get_component_source` 读 `.vue` 源码；开发模式动态读取、改完重启生效，发布模式读发包时内嵌的数据。

## 使用场景

- **查某组件的 Props**：导入 `*Props` 类型看字段，或用 MCP `get_component_api`。
- **查 Events/Slots**：docs-new 组件页 API 表，或 MCP 返回的表格与类型定义。
- **全局注册所有组件**：用 `QswUI` 插件，`app.use(QswUI)`。
- **让 AI 帮写组件代码**：接入 MCP 后让助手调用 `get_component_api` + `get_component_examples`。

## 快速上手

### 从包根导入类型

每个组件的 Props 及相关联合类型从包根导出，命名规律为 `<组件><Props|Emits|相关类型>`：

```ts
import type {
  AlertProps, AlertType,
  ButtonProps, ButtonVariant, ButtonColor, ButtonSize,
  CheckboxProps, CheckboxEmits,
  DrawerProps, DrawerEmits,
  InputProps, InputSize, InputStatus, InputType,
  ModalProps, ModalEmits,
  TableProps, TabsProps, ToastProps,
} from '@qingshu/ui'
```

验证：IDE 对导入类型有补全，且类型检查通过（`vue-tsc --noEmit`）。完整导出清单以 `packages/ui/src/index.ts` 的 `export type` 行为准。

### 用 QswUI 插件全局注册

```ts
import { QswUI } from '@qingshu/ui'
import '@qingshu/ui/style.css'

createApp(App).use(QswUI).mount('#app')
```

`QswUI` 实现 `Plugin` 接口，`install(app: App)` 内部遍历 `const components = [QswAlert, QswAvatar, ..., QswVote]`（42 个）逐个 `app.component`。验证：模板可直接使用 `<qsw-button>` 等标签。按需引入时无需此插件。

### 用 MCP 查询 API

接入[MCP 服务器](/projects/qswui/reference/03-mcp-server.html)后，向 AI 助手提问即可：

- `get_component_api(component="Button")` — 返回 Props/Events/Slots 表格 + TS 类型定义。
- `get_component_docs(component="modal")` — 返回组件文档正文。
- `get_component_examples(component="chat-bubble")` — 返回文档中所有 vue 代码块示例。
- `get_component_source(component="Button")` — 返回该组件的 Vue SFC 源码；无 `format` 参数，旧版形态选择已移除。

API 工具内部：`readComponentApi()` 读 `types.ts` 提取 `defineProps`/`defineEmits` 定义与类型别名，`findComponent()` 做名称归一。验证：`list_components` 返回 42 个组件名称与可用形态，`get_component_api` 对任意组件名返回非空结果。

### API 构成约定

| 部分 | 定义位置 | 导出方式 | 说明 |
| --- | --- | --- | --- |
| Props | `components/<组件>/types.ts` 的 `*Props` + `.vue` 的 `defineProps` | 包根 `export type` | 布尔/字符串/枚举/数组类型 |
| Events | `types.ts` 的 `*Emits` + `defineEmits` | 包根 `export type`（部分组件） | 如 `CheckboxEmits`、`DrawerEmits` |
| 枚举/联合类型 | `types.ts` | 包根 `export type` | 如 `ButtonVariant`、`InputStatus`、`AvatarShape` |
| Slots | docs-new 组件页 API 表 | 文档描述 | 如 Card 的 header/footer、Tooltip 的 content |

## 配置

查询 API 时相关工具参数与行为如下（MCP 详细配置见[MCP 服务器](/projects/qswui/reference/03-mcp-server.html)）。

| 项 | 值 | 说明 |
| --- | --- | --- |
| `component` 参数 | 组件名字符串 | 支持 PascalCase / kebab / 带 Qsw 前缀多种写法 |
| `format` 参数（source） | 已移除 | 当前只返回 Vue SFC；旧版形态选择随快照目录删除而下线 |
| 名称归一 | PascalCase ↔ kebab-case | `findComponent` 统一转换后匹配 |
| 类型来源 | `types.ts` | 开发模式动态读取；发布模式读发包时内嵌数据 |
| 组件基准 | `src/index.ts` 的 `components` 数组 | 42 个，CI 强制一致 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 导出的类型名找不到 | 查 `src/index.ts` 的 `export type` 行 | 只导出声明的类型，未导出的需从组件目录深层 import |
| MCP 查 API 返回空 | 组件名拼写 / 运行模式 | 用 `list_components` 拿准确名称；发布模式数据定格于发包时，开发模式重启后重查 |
| 类型与文档不一致 | 以 `types.ts` 为准 | 文档是快照，类型是构建产出，冲突时信类型 |
| Slots 查不到类型 | Slots 无 TS 类型定义 | 看 docs-new 组件页 API 表的 Slots 栏 |

<div class="faq">
  <div class="faq-item">
    <h4>为什么不在文档里列出每个组件的完整 Props 表？</h4>
    <p>Props 随组件迭代变化，硬编码会失真。类型定义（<code>types.ts</code> → <code>.d.ts</code>）是构建产出，天然与代码同步；MCP 开发模式又能动态读取。二者结合比静态表格更可靠。能力概览见[组件使用](/projects/qswui/guide/02-using-components.html)。</p>
  </div>
  <div class="faq-item">
    <h4>按需引入和 QswUI 插件能混用吗？</h4>
    <p>可以——插件只是批量注册，不影响按需 import。同一组件若两处都注册，Vue 以最后一次为准，行为一致；通常二选一即可。</p>
  </div>
  <div class="faq-item">
    <h4>组件的版本跟包版本一致吗？</h4>
    <p>组件随 <code>@qingshu/ui</code> 包一起发版（当前 <code>0.1.0</code>），没有单独组件版本。仓库整体版本 <code>0.0.24-beta.1</code> 是文档站/CHANGELOG 口径，二者区分见[总览](/projects/qswui/index.html)。</p>
  </div>
</div>

组件清单见[组件使用](/projects/qswui/guide/02-using-components.html)；MCP 工具见[MCP 服务器](/projects/qswui/reference/03-mcp-server.html)。
