---
layout: DocLayout
sidebar: false
title: '03 MCP 服务器'
tagline: '@qsw/mcp-server 的 7 个工具、stdio 通信与各客户端接入配置'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'TypeScript + @modelcontextprotocol/sdk + zod'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

`@qsw/mcp-server`（可执行命令 `qsw-ui-mcp`）是一个 MCP（Model Context Protocol）服务器，让 AI 助手（Claude Desktop、Cursor、VS Code Copilot、JoyCode 等支持 MCP 的客户端）通过 stdio 协议直接查询 Qsw UI 组件库的组件列表、API、文档、示例与三种形态源码。服务器**动态读取项目文件**（组件目录、Markdown 文档、源码），无需预构建数据库——组件文档更新后重启服务器即可生效。

本篇讲清 7 个工具、stdio 通信模型、环境变量与四类客户端配置。组件 API 内容与类型约定见[组件 API 参考](/projects/qswui/reference/01-component-api.html)。MCP 服务器是独立构建单元，包版本 `0.1.0`。

## 核心特性

- **7 个查询工具** — 覆盖列表、API、文档、示例、源码、搜索与配置指南。
- **动态读源码** — 无预构建索引，`scanComponents()` 在启动时扫描组件目录，文档更新后重启即生效。
- **stdio 通信** — 通过 `StdioServerTransport` 与客户端通信，日志写 stderr（不污染协议输出）。
- **三形态源码** — `get_component_source` 支持 `vue` / `tailwind` / `css`，缺失形态返回明确提示。
- **中文搜索** — `search_components` 支持关键词（如「弹窗」「表单」「loading」）。
- **名称灵活** — 所有接受 `component` 的工具支持 PascalCase / 小写 / kebab / `Qsw` 前缀四种写法。
- **根目录自动查找** — 未设 `QSW_UI_ROOT` 时从当前工作目录向上找含 `packages/ui` 的目录。
- **启动自检** — 初始化失败写 stderr 并以退出码 1 结束，日志含加载组件数。

## 使用场景

- **让 AI 写组件代码**：接入后问「给我 Input 组件的 tailwind 源码」，助手调用工具取回可复制代码。
- **查 API 不翻文档**：问「Modal 有哪些 Props」，助手调用 `get_component_api` 返回表格与类型。
- **发现组件**：问「有没有评分组件」，助手用 `search_components` 按中文/英文检索。
- **团队知识统一**：AI 始终读最新源码回答，避免文档与代码版本漂移。

## 快速上手

### 前置条件

- Node.js ≥ 18。
- 已克隆仓库 `e:/cnb.cool/supbose/qsw/ui` 并执行 `pnpm install`。

### 第 1 步：构建

```bash
# 仓库根执行
pnpm install
pnpm --filter @qsw/mcp-server build
```

验证：`packages/mcp-server/dist/index.js` 存在（tsc 产出，`bin` 字段指向它）。

### 第 2 步：配置客户端

各客户端配置本质相同：command 为 `node`，args 指向 `dist/index.js`，env 可设 `QSW_UI_ROOT`。以下 `<项目路径>` 替换为实际绝对路径（如 `e:/cnb.cool/supbose/qsw/ui`）。

**Claude Desktop**（`%APPDATA%\Claude\claude_desktop_config.json`）：

```json
{
  "mcpServers": {
    "qsw-ui": {
      "command": "node",
      "args": ["<项目路径>/packages/mcp-server/dist/index.js"],
      "env": { "QSW_UI_ROOT": "<项目路径>" }
    }
  }
}
```

**Cursor**（项目根 `.cursor/mcp.json`，自动向上查找根目录，无需 `QSW_UI_ROOT`）：

```json
{
  "mcpServers": {
    "qsw-ui": {
      "command": "node",
      "args": ["packages/mcp-server/dist/index.js"]
    }
  }
}
```

**VS Code（GitHub Copilot）**（用户 `settings.json` 或项目 `.vscode/mcp.json`）：

```json
{
  "mcp.servers": {
    "qsw-ui": {
      "command": "node",
      "args": ["<项目路径>/packages/mcp-server/dist/index.js"],
      "env": { "QSW_UI_ROOT": "<项目路径>" }
    }
  }
}
```

**JoyCode / 通用客户端**：新增 stdio 类型服务器，字段同上表（command `node`、args 指向 dist/index.js、env `QSW_UI_ROOT` 可选）。

### 第 3 步：验证

配置后重启客户端，输入框出现 `qsw-ui` 工具图标即成功。试问：

- 「列出 qsw 组件库的所有组件」→ 应返回 42 个组件。
- 「查一下 Modal 组件的 API」→ 应返回 Props/Events 表格。
- 「给我 Input 组件的 tailwind 源码」→ 应返回 HTML 片段。

### 7 个工具

| 工具 | 参数 | 返回 |
| --- | --- | --- |
| `list_components` | 无 | 全部组件名称、中文描述与可用形态（vue/tailwind/css） |
| `get_component_api` | `component` | Props / Events / Slots 表格 + TypeScript 类型定义 |
| `get_component_docs` | `component` | 组件完整 Markdown 文档（docs-new 对应页） |
| `get_component_examples` | `component` | 文档中所有 `vue` 代码块示例，按序号排列 |
| `get_component_source` | `component`、`format`（`vue`/`tailwind`/`css`，默认 vue） | 指定形态源码；CSS 形态返回 HTML + `index.css` |
| `search_components` | 关键词 | 匹配组件（支持中文如「弹窗」「表单」） |
| `get_setup_guide` | 无 | 安装配置指南（npm 安装 / 复制粘贴 / 主题配置） |

`component` 参数接受四种写法：`Button`、`button`、`chat-bubble`、`QswButton`（loader 的 `findComponent` 统一归一为 PascalCase/kebab 后匹配）。

### 三形态源码路径

`get_component_source` 的形态由 `loader.ts` 的路径约定决定：

| format | 路径模板 | 内容 |
| --- | --- | --- |
| `vue` | `packages/ui/src/components/<组件>/<kebab>.vue` | Vue 3 SFC 完整组件 |
| `tailwind` | `packages/ui-components/<组件>/Inline.vue` | 行内 Tailwind/UnoCSS HTML 片段 |
| `css` | `packages/ui-components-css/<组件>/CssClass.vue` + `index.css` | CSS 类模式 HTML + 样式表 |

## 配置

| 变量 / 项 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `QSW_UI_ROOT` | 否 | 自动查找 | 组件库根目录绝对路径；未设则从 cwd 向上找含 `packages/ui` 的目录 |
| bin 命令 | — | `qsw-ui-mcp` | `package.json` 的 `bin` 字段指向 `dist/index.js` |
| 通信协议 | — | stdio | `StdioServerTransport`；日志写 stderr |
| 服务名 / 版本 | — | `qsw-ui-mcp` / `0.1.0` | `McpServer` 初始化参数 |
| 运行时依赖 | — | `@modelcontextprotocol/sdk ^1.0.4`、`zod ^3.24.2` | 协议实现与入参校验 |
| 端口 | — | 无 | stdio 进程通信，无网络端口 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 客户端无工具图标 | dist 是否构建、路径是否正确 | 先 `pnpm --filter @qsw/mcp-server build`，核对 config 中 dist/index.js 绝对路径 |
| 启动即退出 | stderr 日志 | 初始化失败写 stderr 并退出码 1；常见为找不到项目根目录 |
| 根目录找不到 | `QSW_UI_ROOT` 或 cwd | 显式设 `QSW_UI_ROOT` 为含 `packages/ui` 的仓库根 |
| `get_component_source` 报形态不可用 | 该组件是否维护此形态 | 部分组件无 tailwind/css 形态，loader 返回 null，改用 vue |
| 组件名查不到 | 名称写法 | 用 `list_components` 拿准确名；支持四种写法 |
| 文档改了 AI 仍返回旧内容 | 是否需要重启 | 服务器启动时扫描，改文档后重启 MCP 服务器 |

<div class="faq">
  <div class="faq-item">
    <h4>MCP 服务器会修改组件源码吗？</h4>
    <p>不会。7 个工具全是只读查询（list/get/search），服务器仅读文件、不写文件、不联网，通过 stdio 返回文本。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 Cursor 不用设 QSW_UI_ROOT？</h4>
    <p>Cursor 在项目目录内启动 MCP，服务器从 cwd 向上查找含 <code>packages/ui</code> 的目录即可定位根目录；Claude Desktop 从任意位置启动，需显式指定。详见[官方 README](https://cnb.cool/supbose/qsw/ui)。</p>
  </div>
  <div class="faq-item">
    <h4>需要每次改组件都重启服务器吗？</h4>
    <p>需要。服务器启动时调用 <code>scanComponents()</code> 扫描组件目录并缓存，之后不再重扫。组件或文档变化后重启 MCP 服务器即可加载最新内容。</p>
  </div>
</div>

工具背后的类型读取见[组件 API 参考](/projects/qswui/reference/01-component-api.html)；测试方法见[测试与 CI](/projects/qswui/dev/03-testing-and-ci.html)。
