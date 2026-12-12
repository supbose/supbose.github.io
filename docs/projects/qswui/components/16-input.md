---
layout: DocLayout
sidebar: false
title: '16 Input 输入框'
tagline: '文本输入控件，支持三档尺寸、多种原生类型、清除按钮、错误状态与前后置图标插槽'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'Vue 3 SFC + Tailwind + CSS'
---

[← 返回 Qsw UI](/projects/qswui/)

> **权威源**：本页为静态参考补充，Props / Events / Slots 的权威定义见 qsw/ui 仓库 `docs-new/components/input.md`，可交互示例与真机扫码见 [qsw/ui input 组件页](https://ui.qsw.us.ci/components/input)。

## 介绍

Input（`qsw-input`）是 Qsw UI 组件库中的第 16 个组件，权威实现位于 `packages/ui/src/components/Input/`。文本输入控件，支持三档尺寸、多种原生类型、清除按钮、错误状态与前后置图标插槽。

本页是它的独立参考专题：给出能力概览、可复制示例、完整 API 表、类型定义与 Vue SFC 源码位置。组件总数与三处一致性由 CI 脚本 `check-component-sync.cjs` 以 `src/index.ts` 的 `components` 数组为基准强制校验，本页属于该基准派生的文档站组件页之一。

组件的视觉值全部来自 `--qsw-*` Design Token，不硬编码色值或尺寸；换肤与暗色模式见[换肤与暗色模式](/projects/qswui/guide/03-theming-and-dark-mode.html)。查询某组件的精确 Props/Events/Slots 也可用[MCP 服务器](/projects/qswui/reference/03-mcp-server.html)的 `get_component_api` 工具动态读取 `types.ts`。

## 核心特性

- **文本输入控件** — 详见下方示例与 API 表。
- **支持三档尺寸** — 详见下方示例与 API 表。
- **多种原生类型** — 详见下方示例与 API 表。
- **清除按钮** — 详见下方示例与 API 表。
- **错误状态与前后置图标插槽** — 详见下方示例与 API 表。
- **演示主题** — 尺寸 / 类型 / 清除与错误状态 / 禁用与只读 / 前后置图标，覆盖该组件的主要配置项组合。
- **Vue SFC 权威实现** — 42 个组件均为 Vue SFC；旧版 Tailwind / CSS 形态快照目录已从仓库删除。
- **Token 驱动** — 样式只消费 `var(--qsw-*)`，由 `check-tokens.cjs` 在构建与 CI 中强制，覆盖变量即可换肤。
- **类型从包根导出** — `import type { InputSize, InputType, InputStatus, InputProps, InputEmits } from '@qingshu/ui'`，无需深入组件目录。

## 使用场景

- 在业务页面中使用 `qsw-input` 实现对应 UI 需求，入口见下方快速上手。
- 复制 Vue SFC 源码到不使用 `@qingshu/ui` 的项目，需自备 token 与原子类框架；旧版 Tailwind / CSS 快照已删除。
- 通过 MCP `get_component_api(component="Input")` 让 AI 助手读取该组件的最新 API。
- 在 H5 预览应用 `@qingshu/demo-h5` 中扫码查看该组件的真机效果，见[H5 预览应用](/projects/qswui/guide/04-h5-preview.html)。

## 快速上手

### 安装与引入

```bash
pnpm add @qingshu/ui
```

```ts
import { QswInput } from '@qingshu/ui'
import '@qingshu/ui/style.css'
```

或免安装复制源码：从 `packages/ui/src/components/Input/` 取 Vue SFC，或从对应形态目录取 Tailwind / CSS 写法。

### 尺寸

```vue
<qsw-input size="sm" placeholder="小尺寸 sm" />
<qsw-input placeholder="默认尺寸 md" />
<qsw-input size="lg" placeholder="大尺寸 lg" />
```

### 类型

```vue
<qsw-input type="password" placeholder="密码输入框" />
```

### 清除与错误状态

```vue
<script setup lang="ts">
import { ref } from 'vue'
const clearVal = ref('有内容可清除')
const errVal = ref('格式不正确')
</script>

<qsw-input v-model="clearVal" clearable placeholder="可清除" />
<qsw-input v-model="errVal" status="error" placeholder="错误状态" />
```

### 禁用与只读

```vue
<qsw-input placeholder="禁用状态" disabled />
<qsw-input model-value="只读内容" readonly />
```

### 前后置图标

```vue
<qsw-input placeholder="搜索关键词">
  <template #prefix>
    <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <circle cx="11" cy="11" r="7" />
      <path d="M21 21l-4.3-4.3" />
    </svg>
  </template>
</qsw-input>

<qsw-input placeholder="请输入邮箱">
  <template #suffix>
    <span>@example.com</span>
  </template>
</qsw-input>
```


> 说明：示例中的全角双花括号 `｛｛ 值 ｝｝` 表示 Vue 插值绑定值，用来避免文档构建期被当作模板占位符求值；实际编码时改写为对应的半角双花括号。

## 配置（API）

### Props

| 参数 | 说明 | 类型 | 可选值 | 默认值 |
|---|---|---|---|---|
| `modelValue` | 绑定值（v-model） | `string \| number` | — | `''` |
| `type` | 原生 input 类型 | `InputType` | `text` / `password` / `number` / `search` / `email` / `url` / `tel` | `text` |
| `size` | 尺寸 | `InputSize` | `sm` / `md` / `lg` | `md` |
| `placeholder` | 占位文本 | `string` | — | `''` |
| `disabled` | 是否禁用 | `boolean` | — | `false` |
| `readonly` | 是否只读 | `boolean` | — | `false` |
| `clearable` | 是否显示清除按钮 | `boolean` | — | `false` |
| `status` | 状态 | `InputStatus` | `default` / `error` | `default` |
| `name` | 原生 name 属性 | `string` | — | `''` |
| `id` | 原生 id 属性 | `string` | — | `''` |
| `maxlength` | 原生 maxlength 属性 | `string \| number` | — | — |

### Slots

| 插槽名 | 说明 |
|---|---|
| `prefix` | 输入框前置内容 |
| `suffix` | 输入框后置内容 |

### Events

| 事件名 | 说明 | 回调参数 |
|---|---|---|
| `update:modelValue` | 值变化时触发 | `(value: string)` |
| `input` | 输入时触发 | `(value: string)` |
| `change` | 值改变且失焦时触发 | `(value: string)` |
| `focus` | 获得焦点时触发 | `(event: FocusEvent)` |
| `blur` | 失去焦点时触发 | `(event: FocusEvent)` |
| `clear` | 点击清除按钮时触发 | — |

### 类型定义

```ts
export type InputSize = 'sm' | 'md' | 'lg'
export type InputType = 'text' | 'password' | 'number' | 'search' | 'email' | 'url' | 'tel'
export type InputStatus = 'default' | 'error'

export interface InputProps {
  modelValue?: string | number
  type?: InputType
  size?: InputSize
  placeholder?: string
  disabled?: boolean
  readonly?: boolean
  clearable?: boolean
  status?: InputStatus
  name?: string
  id?: string
  maxlength?: string | number
}

export interface InputEmits {
  (e: 'update:modelValue', value: string): void
  (e: 'input', value: string): void
  (e: 'change', value: string): void
  (e: 'focus', event: FocusEvent): void
  (e: 'blur', event: FocusEvent): void
  (e: 'clear'): void
}
```

使用类型：

```ts
import type { InputProps, InputEmits, InputSize, InputType, InputStatus } from '@qingshu/ui'
```

## 组件源码

当前仓库只维护一种组件形态：**Vue SFC**，位于 `packages/ui/src/components/<组件>/`。旧版 Tailwind 行内类与 CSS 类快照目录（`packages/ui-components/`、`packages/ui-components-css/`）已从源码删除。

| 项目 | 位置 | 说明 |
| --- | --- | --- |
| Vue SFC（权威） | `packages/ui/src/components/Input/` | 唯一形态，组件逻辑与类型定义同源 |
| 类型定义 | 同目录 `types.ts` | 构建产出 `.d.ts`，由包根统一导出 |
| MCP 源码查询 | `get_component_source` | 只接受 `component` 参数，返回 Vue SFC |

复制 Vue SFC 到不使用 `@qingshu/ui` 的工程时，需自行带上 `packages/ui/src/styles/index.scss` 的 token 定义，否则颜色与尺寸会退化为浏览器默认值。

## 注意事项

| 现象 | 先检查 | 怎么处理 |
| --- | --- | --- |
| `qsw-input` 未渲染或样式缺失 | 是否引入 `@qingshu/ui/style.css` | 入口引入一次全局样式，token 才会生效 |
| 需要 Tailwind / CSS 形态 | 源码目录 | 快照目录已删除，复制 Vue SFC 模板到自己的工程 |
| Props 类型导入失败 | `src/index.ts` 是否导出了该类型 | 从包根导入对应类型；未导出的需从组件目录深层 import |
| 文档示例与源码行为不一致 | `types.ts` 与 `docs-new/components/input.md` | 源码是权威，文档是快照；冲突时以 `types.ts` 为准 |
| 组件数与本页编号不符 | 跑 `pnpm run check:sync` | 基准是 `src/index.ts` 的 `components` 数组，不是 readme |

<div class="faq">
  <div class="faq-item">
    <h4>Input 输入框有几种形态？能只复制一种吗？</h4>
    <p>可以。当前只有 Vue SFC 一种形态，是权威实现且 42 个组件全量覆盖；旧版 Tailwind / CSS 快照已删除。复制时需自行带上 `packages/ui/src/styles/index.scss` 的 token 定义，否则颜色与尺寸会退化为浏览器默认值。</p>
  </div>
  <div class="faq-item">
    <h4>怎么拿到 Input 输入框最新的 Props 定义？</h4>
    <p>三条通道：从包根导入 <code>InputSize</code> 类型、读 <code>docs-new/components/input.md</code> 的 API 表、或用 MCP <code>get_component_api(component="Input")</code> 动态读取 <code>types.ts</code>。三者中类型定义随构建产出，最可靠。</p>
  </div>
  <div class="faq-item">
    <h4>示例里的全角双花括号是什么？</h4>
    <p>那是文档为规避构建期插值求值而使用的书写形式，表示「此处绑定一个响应式值」。实际写 Vue 模板时改成半角双花括号即可，组件行为不变。</p>
  </div>
</div>

组件清单见[组件使用](/projects/qswui/guide/02-using-components.html)；API 通用约定见[组件 API 参考](/projects/qswui/reference/01-component-api.html)；Token 默认值见[Design Token 参考](/projects/qswui/reference/02-design-tokens.html)。
