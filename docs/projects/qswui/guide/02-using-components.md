---
layout: DocLayout
sidebar: false
title: '02 组件使用'
tagline: '42 个组件的能力清单、Vue SFC 源码与命名/样式共同约定'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'Vue 3 SFC + Tailwind + CSS'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

本篇是 Qsw UI 组件的「地图」：列出全部 42 个组件的标签名、中文说明与主要能力，说明组件源码形态（仅 Vue SFC）与获取方式，并给出贯穿所有组件的命名与样式约定。组件以 `packages/ui/src/index.ts` 的 `components` 数组为唯一注册基准，该数组由 CI 的 `check-component-sync.cjs` 强制与文档站、H5 演示保持一致。

组件的精确 Props/Events/Slots 定义不在本文逐一展开——类型从包根导出，可用 `import type { AlertProps } from '@qingshu/ui'` 获取，或通过[MCP 服务器](/projects/qswui/reference/03-mcp-server.html)的 `get_component_api` 工具向 AI 查询。本文聚焦「有哪些组件、怎么选形态、共同规则是什么」。

## 核心特性

- **42 个组件，统一前缀** — 组件名统一 `Qsw` 前缀（PascalCase，如 `QswButton`）/ `qsw-` 前缀（标签，如 `<qsw-button>`），CSS 类名 `qsw-` 前缀 + BEM。
- **单一源码形态** — 每个组件以 Vue SFC 为权威实现，共 42 个；旧版 Tailwind 行内类与 CSS 类快照目录已删除。
- **Token 驱动样式** — 全部视觉值来自 `--qsw-*` 变量（当前 74 个），无硬编码色值/尺寸，覆盖变量即可换肤。
- **类型从包根导出** — `AlertProps`、`ButtonProps`、`ModalProps` 等可直接导入，无需深入组件目录。
- **Dark composable** — `useDark()` 提供 light/dark/auto 三态主题切换，支持局部换肤，默认持久化到 `localStorage` 键 `qsw-theme`。
- **纯 DOM 为主** — 95% 以上组件不含 JS 逻辑（纯展示 + CSS）；Modal/Drawer/Toast 等交互组件含必要状态管理。

## 使用场景

- **查有没有现成组件**：在本页组件清单按名称/能力检索，找到后用[安装与引入](/projects/qswui/guide/01-getting-started.html)的方式引入。
- **选源码形态**：业务用 Tailwind → 复制 tailwind 形态；无原子类框架 → 复制 CSS 形态或直接用 `@qingshu/ui`；要完整 Vue 能力 → 用 `@qingshu/ui`。
- **查组件精确 API**：导入 Props 类型，或用 MCP `get_component_api` / `get_component_source` 工具。
- **换肤 / 暗色模式**：见[换肤与暗色模式](/projects/qswui/guide/03-theming-and-dark-mode.html)。

## 快速上手

### 完整组件清单（42）

以下标签名、说明与能力取自 `docs-new/components/index.md`，组件数由 `src/index.ts` 注册数组确认。

| 标签 | 说明 | 主要能力 |
| --- | --- | --- |
| `<qsw-alert>` | 静态反馈提示 | 4 种语义类型、内置图标、操作区插槽、可关闭 |
| `<qsw-avatar>` | 用户头像 | 图片/文字回退、3 档尺寸、圆形/方形 |
| `<qsw-badge>` | 状态标签 | 4 种语义色、3 档尺寸、圆点模式、胶囊圆角 |
| `<qsw-breadcrumb>` | 层级导航 | 自定义分隔符、链接导航、当前页标记 |
| `<qsw-button>` | 触发操作 | 2 种变体、5 种语义色、3 档尺寸、图标插槽、禁用态 |
| `<qsw-card>` | 内容容器 | 标题/副标题、页眉页脚插槽、4 档阴影、悬浮交互 |
| `<qsw-chat-bubble>` | 聊天气泡 | 左右方向、头像、署名时间 |
| `<qsw-checkbox>` | 多选 | 布尔/数组双模式、半选状态、禁用态 |
| `<qsw-col>` | 栅格列 | span/offset/push/pull、响应 Row gutter |
| `<qsw-collapse>` | 折叠展开 | v-model 控制、默认展开、禁用态 |
| `<qsw-divider>` | 内容分割 | 文字对齐、虚线、弱化样式 |
| `<qsw-drawer>` | 侧边抽屉 | v-model:visible、四向弹出、遮罩关闭、ESC 关闭、标题/页脚插槽 |
| `<qsw-dropdown>` | 下拉菜单 | hover/click 触发、菜单项配置、禁用/分隔线、右对齐 |
| `<qsw-group>` | 按钮拼接 | 横向/纵向排列、边框重叠、首尾圆角 |
| `<qsw-icon>` | 字体图标 | 类名传入、语义色、4 档尺寸、宽高自定义 |
| `<qsw-input>` | 文本输入 | 3 档尺寸、7 种类型、清除按钮、错误态、前后置插槽 |
| `<qsw-input-otp>` | 验证码输入 | 自定义格数、键盘导航、粘贴分发、完成回调 |
| `<qsw-list>` | 单元格列表 | 数组驱动、图标箭头、卡片式、可点击 |
| `<qsw-loading>` | 加载等待 | spinner/dots 双变体、3 档尺寸、无障碍标签 |
| `<qsw-login>` | 登录表单 | 账号密码/手机验证码双模式、内置校验、协议勾选 |
| `<qsw-modal>` | 对话框 | v-model 显隐、遮罩关闭、ESC 关闭、滚动锁定、Teleport、标题/页脚插槽 |
| `<qsw-navbar>` | 顶部导航 | 基础/居中布局、导航项高亮、logo/actions 插槽 |
| `<qsw-pagination>` | 分页导航 | v-model:current、省略号折叠、圆形按钮、简洁模式 |
| `<qsw-progress>` | 进度展示 | 4 种语义色、3 档高度、百分比标签 |
| `<qsw-radio>` | 单选 | 字符串/数字/布尔值、同组互斥、禁用态 |
| `<qsw-range>` | 范围选择 | 步长、区间限制、禁用态、accent-color 原生着色 |
| `<qsw-rating>` | 星级评分 | 自定义最大星级、禁用只读、键盘无障碍 |
| `<qsw-row>` | 栅格行 | 24 栅格、gutter 间距、flex 对齐 |
| `<qsw-select>` | 下拉选择 | v-model 绑定、选项禁用、点击外部收起 |
| `<qsw-skeleton>` | 加载占位 | 文本/圆形/矩形、多行模式、自定义尺寸 |
| `<qsw-stat>` | 指标展示 | 上升/下降/持平趋势、图标插槽 |
| `<qsw-stepper>` | 步进器 | 范围步长限制、禁用态、方形/圆形 |
| `<qsw-steps>` | 步骤条 | 水平/垂直方向、完成勾选、进行中高亮 |
| `<qsw-svg>` | SVG 图标 | 内联/路径/base64 三种数据源、语义色着色、三档尺寸 |
| `<qsw-switch>` | 开关切换 | 3 档尺寸、文字标签、禁用态、ARIA 无障碍 |
| `<qsw-table>` | 数据表格 | 列配置、斑马纹、边框、自定义单元格插槽 |
| `<qsw-tabs>` | 内容分组 | v-model 切换、下划线/卡片/胶囊三变体 |
| `<qsw-text>` | 文本展示 | 语义色、尺寸、脱敏、金额格式化、省略号 |
| `<qsw-toast>` | 轻提示 | 命令式 API、6 种类型、3 档位置、手动关闭 |
| `<qsw-tooltip>` | 文字气泡 | 四向弹出、5 种主题色、自定义内容插槽 |
| `<qsw-upload>` | 文件选择 | 按钮/卡片变体、类型限制、多选、禁用 |
| `<qsw-vote>` | 多选投票 | 标题描述、选项多选、提交事件 |

### 组件源码形态

当前仓库只有一种组件形态：**Vue SFC**，共 42 个，全部位于 `packages/ui/src/components/<组件>/`，每个组件目录含 `<kebab>.vue` 与 `types.ts`。旧版的 Tailwind 行内类（`packages/ui-components/`）与 CSS 类（`packages/ui-components-css/`）快照目录已从仓库删除，源码中不再维护。

| 项目 | 位置 | 说明 |
| --- | --- | --- |
| Vue SFC | `packages/ui/src/components/<组件>/<kebab>.vue` | 唯一权威形态，42 个组件全覆盖 |
| 类型定义 | 同目录 `types.ts` | 构建产出 `.d.ts`，包根统一导出 |
| MCP 源码查询 | `get_component_source` | 只接受 `component` 参数，返回 Vue SFC；无 `format` 参数 |

若业务项目使用 Tailwind / UnoCSS，直接把 Vue SFC 的模板与 class 复制到自己的工程即可；组件本体不依赖预置的 Tailwind 快照目录。

### 按需引入与类型

```vue
<script setup lang="ts">
import { QswButton, QswModal, QswToast } from '@qingshu/ui'
import type { ButtonProps, ButtonVariant } from '@qingshu/ui'
</script>
```

查询某个组件的完整 Props/Events/Slots 有三种方式：

1. 从包根导入对应 `*Props` 类型，IDE 自动补全。
2. 阅读 `docs-new/components/<组件>.md` 的 API 表格。
3. 用 MCP `get_component_api`（component 参数支持 `Button` / `button` / `QswButton` / `chat-bubble` 多种写法）。

## 配置

组件的共同约定如下（详细 token 默认值见[Design Token 参考](/projects/qswui/reference/02-design-tokens.html)）。

| 约定 | 规则 | 说明 |
| --- | --- | --- |
| 组件命名 | `Qsw` + PascalCase / `qsw-` + kebab-case | 如 `QswButton` / `<qsw-button>` |
| CSS 类名 | `qsw-` 前缀 + BEM | 如 `qsw-btn`、`qsw-btn--primary` |
| 视觉值 | 全部 `var(--qsw-*)` | 禁止硬编码，由 `check-tokens.cjs` 强制 |
| Props 类型 | 从包根导出 | `import type { ButtonProps } from '@qingshu/ui'` |
| 主题模式 | `useDark()`：light / dark / auto | 默认存 `localStorage` 键 `qsw-theme` |
| 样式入口 | `@qingshu/ui/style.css` | 全局一次；组件 CSS 合并为单文件 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| MCP 查不到某组件源码 | 组件名写法 | Vue SFC 覆盖全部 42 个组件；用 `list_components` 拿准确名称 |
| 需要 Tailwind / CSS 形态 | 源码目录 | 快照目录已删除，复制 Vue SFC 模板到自己的工程 |
| 组件名大小写不确定 | 用 MCP 的模糊匹配 | `get_component_api` 接受 `QswButton`/`button`/`chat-bubble` 写法 |
| 文档组件数与源码不符 | 跑 `pnpm run check:sync` | 基准是 `src/index.ts` 的 components 数组，不是 readme |

<div class="faq">
  <div class="faq-item">
    <h4>还提供多种源码形态吗？</h4>
    <p>不提供。旧版 Tailwind / CSS 快照目录已删除，现在只有 Vue SFC 一种形态，含完整 Props/类型/交互，42 个组件全覆盖。需要其他写法时复制 Vue SFC 模板自行改造，并自备 token 与原子类框架。</p>
  </div>
  <div class="faq-item">
    <h4>readme 说 30+ 组件，这里为什么是 42？</h4>
    <p>readme 是早期 TailUno 演示阶段旧描述。组件数以 <code>src/index.ts</code> 注册数组与 <code>docs-new/components/index.md</code> 的 42 为准，且由 <code>check:sync</code> 在 CI 强制。详见[总览注意事项](/projects/qswui/index.html)。</p>
  </div>
  <div class="faq-item">
    <h4>能只复制单个组件、不带整套 token 吗？</h4>
    <p>不建议。组件样式依赖 <code>--qsw-*</code> 变量，缺 token 时颜色/尺寸会退化为浏览器默认值。至少引入 <code>packages/ui/src/styles/index.scss</code> 的 token 定义，或整体引入 <code>@qingshu/ui/style.css</code>。</p>
  </div>
</div>

组件 API 细节见[组件 API 参考](/projects/qswui/reference/01-component-api.html)；换肤见[换肤与暗色模式](/projects/qswui/guide/03-theming-and-dark-mode.html)。
