---
layout: DocLayout
sidebar: false
title: '03 MCP 服务器'
tagline: '@qingshu/ui-mcp-server 的双模式、7 个工具与 npx 零配置接入'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'TypeScript + @modelcontextprotocol/sdk + zod'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

`@qingshu/ui-mcp-server`（可执行命令 `qsw-ui-mcp`，包版本 `0.1.0`）是一个 MCP（Model Context Protocol）服务器，让 AI 助手（Claude Desktop、Cursor、VS Code Copilot、Trae 等支持 MCP 的客户端）通过 stdio 协议查询 Qsw UI 组件库的组件列表、API、文档、示例与 Vue SFC 源码。

与旧版 `@qsw/mcp-server` 单一"动态读源码"模式不同，当前包支持**双模式**：

- **发布模式（默认）**：读取 npm 包内嵌的 `dist/metadata.json`，构建时从仓库定格 42 个组件的 API、文档、示例与源码，**无需克隆仓库**。
- **开发模式**：设置 `QSW_UI_ROOT`，或工作目录在本仓库内，实时读取仓库源码与文档；改完重启服务器即生效。

本篇讲清双模式判定、7 个工具、stdio 通信、各客户端配置、数据来源与排错。组件 API 内容与类型约定见[组件 API 参考](/projects/qswui/reference/01-component-api.html)。MCP 服务器是独立构建单元，包版本 `0.1.0`，与根工程版本互不影响。

## 核心特性

- **双模式运行** — 发布模式内嵌数据零依赖仓库，开发模式实时读源码；由 `tryFindProjectRoot()` 能否定位到 `packages/ui` 决定。
- **7 个查询工具** — 覆盖列表、API、文档、示例、源码、搜索与配置指南。
- **npx 零配置接入** — 客户端配 `npx -y @qingshu/ui-mcp-server` 即可，前置仅 Node.js ≥ 18。
- **内嵌 metadata** — 发布时 `scripts/gen-metadata.mjs` 复用 `loader.js` 提取逻辑生成 `dist/metadata.json`，运行时零仓库依赖。
- **stdio 通信** — `StdioServerTransport` 与客户端通信，启动信息写 stderr（不污染协议输出）。
- **中文搜索** — `search_components` 按名称、描述、文档内容加权匹配，支持「弹窗」「表单」「loading」。
- **名称灵活** — 所有接受 `component` 的工具经 `findComponent()` 归一，支持 PascalCase / 小写 / kebab / `Qsw` 前缀四种写法。
- **只读安全** — 7 个工具全是只读查询，仅读文件、不写文件、不联网。

## 使用场景

- **让 AI 写组件代码**：接入后问「给我 Input 组件的示例」，助手调用 `get_component_examples` 取回可复制代码。
- **查 API 不翻文档**：问「Modal 有哪些 Props」，助手调用 `get_component_api` 返回表格与类型。
- **发现组件**：问「有没有评分组件」，助手用 `search_components` 按中文/英文检索。
- **零仓库接入**：业务机器不克隆组件库仓库，npx 直接跑发布模式拿内嵌数据。
- **组件库开发**：在仓库内改文档后重启 MCP，助手立刻读到最新内容。

## 快速上手

### 方式 A：发布模式（推荐，npx 零配置）

前置条件仅 Node.js ≥ 18，无需克隆仓库、无需安装。各客户端配置本质相同：command 为 `npx`，args 为 `-y @qingshu/ui-mcp-server`。

**Claude Desktop**（Windows：`%APPDATA%\Claude\claude_desktop_config.json`；macOS：`~/Library/Application Support/Claude/claude_desktop_config.json`）：

```json
{
  "mcpServers": {
    "qsw-ui": {
      "command": "npx",
      "args": ["-y", "@qingshu/ui-mcp-server"]
    }
  }
}
```

**Cursor**（项目根 `.cursor/mcp.json` 或全局 MCP 设置）：

```json
{
  "mcpServers": {
    "qsw-ui": {
      "command": "npx",
      "args": ["-y", "@qingshu/ui-mcp-server"]
    }
  }
}
```

**VS Code（Copilot）**（`.vscode/mcp.json` 的 `servers` 字段）：

```json
{
  "servers": {
    "qsw-ui": {
      "command": "npx",
      "args": ["-y", "@qingshu/ui-mcp-server"]
    }
  }
}
```

**Trae / 通用客户端**：新增 stdio 类型服务器，command 填 `npx`，args 填 `-y @qingshu/ui-mcp-server`。

### 方式 B：开发模式（组件库仓库内）

```bash
# 仓库根执行
pnpm install
pnpm --filter @qingshu/ui-mcp-server build   # tsc 编译 + 生成内嵌 metadata.json
node packages/ui-mcp-server/dist/index.js # 在仓库内启动 → 自动进入开发模式
```

验证：`packages/ui-mcp-server/dist/index.js` 存在（`bin` 字段指向它，`tsc` 产出）。若在其他目录启动但想强制读仓库，设置 `QSW_UI_ROOT` 为仓库根目录绝对路径。

### 第 3 步：验证接入

配置后重启客户端，工具列表出现 `qsw-ui` 即成功。试问：

- 「列出 qsw 组件库的所有组件」→ 应返回 42 个组件。
- 「查一下 Modal 组件的 API」→ 应返回 Props / Events 表格。
- 「给我 Input 组件的示例」→ 应返回 Vue 代码块。

## 双模式与数据来源

| 模式 | 触发条件 | 数据来源 | 更新时机 |
| --- | --- | --- | --- |
| 发布模式 | 默认（npx 或仓库外运行） | npm 包内嵌 `dist/metadata.json` | 发包时定格；需新版本才更新 |
| 开发模式 | 设置 `QSW_UI_ROOT`，或 cwd 在含 `packages/ui` 的仓库内 | 实时读取仓库源码与文档 | 改文件后重启服务器即生效 |

`tryFindProjectRoot()` 判定逻辑：先查 `QSW_UI_ROOT`（须含 `packages/ui`），否则从 cwd 向上最多 10 层找含 `packages/ui` 的目录；找不到返回 null → 回退发布模式的内嵌数据。启动 stderr 会打印模式，便于确认：

- `[qsw-ui-mcp] 已启动，加载 42 个组件（开发模式（项目根目录：...））`
- `[qsw-ui-mcp] 已启动，加载 42 个组件（发布模式（内嵌 metadata））`

开发模式下各工具的数据来源：

| 数据 | 来源 |
| --- | --- |
| 组件索引 | `packages/ui/src/components/*/` 目录扫描 |
| API 表格 | `docs-new/components/*.md` 的 Props / Events / Slots 表格 |
| 类型定义 | `docs-new/components/*.md` 的 ts 代码块（回退 `types.ts`） |
| 示例代码 | `docs-new/components/*.md` 的 vue 代码块 |
| Vue 源码 | `packages/ui/src/components/*/<kebab>.vue` |

发布模式下，上述数据在构建时由 `scripts/gen-metadata.mjs` 提取为 `dist/metadata.json` 打进 npm 包，字段含 `name` / `kebab` / `vueName` / `description` / `summary` / `vueDir` / `docFile` / `docs` / `api` / `examples` / `source`。

## 7 个工具

| 工具 | 参数 | 返回 |
| --- | --- | --- |
| `list_components` | 无 | 全部 42 个组件的名称、kebab、组件注册名与中文描述 |
| `get_component_api` | `component` | Props / Events / Slots 表格 + TypeScript 类型定义 |
| `get_component_docs` | `component` | 组件完整 Markdown 文档 |
| `get_component_examples` | `component` | 文档中所有 vue 代码块，按「示例 1/2…」排列 |
| `get_component_source` | `component` | 组件的 Vue SFC 源码（**仅 Vue 形态**，无 `format` 参数） |
| `search_components` | `query` | 按名称、中文描述、文档内容加权匹配的组件列表 |
| `get_setup_guide` | 无 | 安装配置指南（npm 安装 / 全量或按需引入 / 主题 token / 暗黑模式） |

`component` 参数接受四种写法：`Button`、`button`、`chat-bubble`、`QswButton`。`findComponent()` 先把输入归一为 PascalCase 与 kebab，再匹配组件的 `name` 或 `kebab`，因此大小写与前缀不影响查询。找不到时返回提示，引导用 `list_components` 或 `search_components`。

`get_component_source` 的行为与旧版不同：旧版接受 `format` 参数返回 Tailwind / CSS 三形态源码，当前 tools.ts 只接受 `component`，返回单一 Vue SFC；Tailwind 与 CSS 形态目录已从仓库移除，详见[组件使用](/projects/qswui/guide/02-using-components.html)。

## 配置

| 变量 / 项 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `QSW_UI_ROOT` | 否 | 自动查找 | 组件库根目录绝对路径；设置后强制读仓库源码，未设则从 cwd 向上找 `packages/ui`，找不到回退内嵌数据 |
| npm 包名 | — | `@qingshu/ui-mcp-server` | 发布模式的包，含内嵌 `dist/metadata.json` |
| bin 命令 | — | `qsw-ui-mcp` | `package.json` 的 `bin` 字段指向 `dist/index.js` |
| 通信协议 | — | stdio | `StdioServerTransport`；日志写 stderr |
| 服务名 / 版本 | — | `qsw-ui-mcp` / `0.1.0` | `McpServer` 初始化参数 |
| 运行时依赖 | — | `@modelcontextprotocol/sdk ^1.0.4`、`zod ^3.24.2` | 协议实现与入参校验 |
| 开发依赖 | — | `@types/node ^22.13.5`、`typescript ^5.7.3` | 类型与编译 |
| 端口 | — | 无 | stdio 进程通信，无网络端口 |

构建与发布脚本：

| 命令 | 作用 |
| --- | --- |
| `pnpm --filter @qingshu/ui-mcp-server build` | `tsc` 编译 + 生成 `dist/metadata.json` |
| `pnpm --filter @qingshu/ui-mcp-server dev` | `tsc --watch`，仅监听编译，不重新生成 metadata |
| `node packages/ui-mcp-server/test.mjs` | 集成测试，覆盖 7 工具与错误处理（开发模式） |
| `npx -y @qingshu/ui-mcp-server@latest` | 取发布模式的最新数据 |

npm 发布由 `.cnb.yml` 的手动流水线完成：web 按钮触发，`pnpm --filter @qingshu/ui-mcp-server build` 后 `publish --no-git-checks`，registry 与 access 由包内 `publishConfig` 固定为 npmjs / public，认证用 `NPM_TOKEN`。

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 客户端无工具图标 | 配置 JSON 是否正确、是否重启 | 配置无注释无尾逗号；Claude Desktop 需完全退出重开 |
| npx 首次启动慢或失败 | 网络是否可达 npmjs | npx 首次运行需联网下载包，确认 registry 可达 |
| 启动即退出 | stderr 日志 | 初始化失败写 stderr 并以退出码 1 结束；常见为内嵌数据文件缺失或根目录定位失败 |
| 发布模式查不到新组件 | 包版本是否是最新 | 内嵌数据发包时定格，用 `@latest` 取新版本；仓库内改文档不会进入已发布包 |
| 开发模式改了没生效 | 是否重启 | 开发模式启动时读取数据，改完重启 MCP 服务器即生效 |
| `get_component_source` 无形态参数 | 调用方式 | 当前只返回 Vue SFC，不再接受 `format`；Tailwind/CSS 形态已移除 |
| 组件名查不到 | 名称写法 | 用 `list_components` 拿准确名；四种写法均支持 |
| Windows 路径问题 | 配置里的斜杠 | 用正斜杠 `/` 或双反斜杠 `\\`，如 `e:/cnb.cool/supbose/qsw/ui` |

**发布状态提示**：取证时 `https://registry.npmjs.org/@qingshu%2Fui-mcp-server` 与 `https://registry.npmjs.org/@qingshu%2Fui` 均返回 200，两个包已在 npmjs 正式上架，发布模式（方式 A）的 npx 配置可直接用。npm 包版本与仓库整体版本独立：包版本 `0.1.0`，仓库整体 `0.0.24-beta.1`。若公司内网无法访问 npmjs，可改用开发模式（方式 B）读取仓库源码，或按包内 `publishConfig` 把包发到自有 registry。

<div class="faq">
  <div class="faq-item">
    <h4>MCP 服务器会修改组件源码吗？</h4>
    <p>不会。7 个工具全是只读查询（list / get / search），服务器仅读文件、不写文件、不联网，通过 stdio 返回文本。</p>
  </div>
  <div class="faq-item">
    <h4>发布模式和开发模式怎么选？</h4>
    <p>普通用户用 npx 发布模式，零配置、无需仓库；组件库开发者在仓库内运行自动进开发模式，读最新源码。设置 <code>QSW_UI_ROOT</code> 可强制进开发模式。</p>
  </div>
  <div class="faq-item">
    <h4>为什么不再提供 Tailwind / CSS 形态源码？</h4>
    <p>仓库已删除 <code>packages/ui-components</code> 与 <code>packages/ui-components-css</code> 两个快照目录，MCP 的 <code>get_component_source</code> 相应收窄为仅 Vue SFC。组件库本体仍是 <code>@qingshu/ui</code>，详见[组件使用](/projects/qswui/guide/02-using-components.html)。</p>
  </div>
</div>

工具背后的类型读取见[组件 API 参考](/projects/qswui/reference/01-component-api.html)；测试方法见[测试与 CI](/projects/qswui/dev/03-testing-and-ci.html)。
