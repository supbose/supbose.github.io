---
layout: DocLayout
sidebar: false
title: 'Qsw UI 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

Qsw UI 是一套基于 Vue 3 + TypeScript 的轻量组件库：42 个组件以 `--qsw-*` CSS 变量为实现主题，95% 以上组件为纯 DOM + CSS，build 产物是一份 `style.css` 加 ESM/CJS 双格式 JS。仓库是 pnpm workspace 单仓多包，从 `@qingshu/ui` 组件库、`@qingshu/demo-h5` 预览应用、`@qingshu/ui-mcp-server` MCP 服务器到两套 VitePress 文档站，在同一仓库内构建与校验。

本页是全部文档的索引，按「使用指南 / 参考手册 / 组件 / 部署运维 / 开发维护」五类组织，共 58 篇。每篇都可以单独阅读，跨篇引用使用站内链接。

- 当前版本：仓库整体 `0.0.24-beta.1`（根 `package.json` 顶层 `version`，与 CHANGELOG 一致）；可发布组件库 `@qingshu/ui` 为 `0.1.0`——两者是不同构建单元，分别记录
- 运行时要求：业务项目 Vue ≥ 3.3；源码构建需 Node.js ≥ 18 与 pnpm
- 组件权威计数：42 个（以 `packages/ui/src/index.ts` 的 `components` 数组为准，由 CI 强制）

## 文档分类

### 使用指南

面向业务开发者，从安装到日常使用与换肤。

| 文档 | 内容 |
| --- | --- |
| [01 安装与引入](/projects/qswui/guide/01-getting-started.html) | npm 安装与免安装复制源码两条路线、全局样式引入、按需/全局注册、首个组件冒烟验证 |
| [02 组件使用](/projects/qswui/guide/02-using-components.html) | 42 组件清单与能力、Vue SFC 源码位置、常用组件用法与共同约定 |
| [03 换肤与暗色模式](/projects/qswui/guide/03-theming-and-dark-mode.html) | 覆盖 `--qsw-*` token 换肤、`useDark()` 三种模式、亮/暗/护眼三套主题、演示面板下限约束 |
| [04 H5 预览应用](/projects/qswui/guide/04-h5-preview.html) | `@qingshu/demo-h5` 启动与构建、演示文件约定、真机扫码预览与同步到文档站机制 |
| [05 在线预览与真机查看](/projects/qswui/guide/05-online-preview.html) | 本站为静态参考；权威文档站与 H5 预览应用的入口、真机扫码步骤、外链约定 |

### 参考手册

面向精确查询与集成，给 API、token、工具与边界。

| 文档 | 内容 |
| --- | --- |
| [01 组件 API 参考](/projects/qswui/reference/01-component-api.html) | Props/Events/Slots 类型约定、类型导出、`QswUI` 插件、组件名前缀规则与查询方式 |
| [02 Design Token 参考](/projects/qswui/reference/02-design-tokens.html) | 74 个 token 分组全表、默认值、三套主题覆盖、边框宽度/透明度两个维度、编译期 mixin |
| [03 MCP 服务器](/projects/qswui/reference/03-mcp-server.html) | 7 个 MCP 工具、stdio 通信、Claude/Cursor/VS Code 配置、`QSW_UI_ROOT`、启动与排错 |
| [04 限制与错误](/projects/qswui/reference/04-limits-and-errors.html) | VitePress alpha 限制、token 合规约束、三处一致性规则、常见错误与退出码 |

### 组件

42 个组件逐篇参考：Props / Events / Slots、类型定义、可复制示例与 Vue SFC 源码位置。每篇为静态快照并标注权威源外链；可交互示例与真机扫码请到 qsw/ui 文档站。

| 文档 | 内容 |
| --- | --- |
| [01 Alert 提示](/projects/qswui/components/01-alert.html) | 用于页面中展示重要的静态反馈信息，支持四种语义类型、内置图标、操作区插槽与可关闭 |
| [02 Avatar 头像](/projects/qswui/components/02-avatar.html) | 用于展示用户或事物的头像，支持图片、文字回退、三种尺寸与圆形/方形 |
| [03 Badge 徽标](/projects/qswui/components/03-badge.html) | 用于显示计数、状态标签或圆点提示，支持四种语义色、三种尺寸与胶囊圆角 |
| [04 Breadcrumb 面包屑](/projects/qswui/components/04-breadcrumb.html) | 显示当前页面在层级结构中的位置，支持自定义分隔符与链接导航 |
| [05 Button 按钮](/projects/qswui/components/05-button.html) | 按钮用于触发一个即时操作，支持两种变体、五种语义色与三档尺寸 |
| [06 Card 卡片](/projects/qswui/components/06-card.html) | 通用内容容器，支持标题/副标题、页眉页脚插槽、四档阴影与悬浮交互 |
| [07 ChatBubble 气泡](/projects/qswui/components/07-chat-bubble.html) | 聊天气泡，支持左右对话方向、头像、署名与时间 |
| [08 Checkbox 复选框](/projects/qswui/components/08-checkbox.html) | 用于多选场景，支持布尔绑定与数组多选组、半选状态、禁用态 |
| [09 Col 栅格列](/projects/qswui/components/09-col.html) | 24 栅格系统的列容器，必须作为 [Row 栅格行](/projects/qswui/components/28-row.html) 的子组件使用。支持 `span` |
| [10 Collapse 折叠面板](/projects/qswui/components/10-collapse.html) | 可展开/收起的内容区域，通过 `v-model` 控制展开状态，支持默认展开与禁用 |
| [11 Divider 分割线](/projects/qswui/components/11-divider.html) | 区隔内容的分割线，支持虚线、文字对齐与弱化样式 |
| [12 Drawer 抽屉](/projects/qswui/components/12-drawer.html) | 从屏幕边缘滑出的面板，常用于筛选、导航与快捷操作。支持四个方向、遮罩关闭与 ESC 关闭 |
| [13 Dropdown 下拉菜单](/projects/qswui/components/13-dropdown.html) | 点击或悬停触发器展开菜单列表，支持分隔线、禁用项与自定义菜单插槽 |
| [14 Group 按钮组](/projects/qswui/components/14-group.html) | 将多个按钮拼接为一组，相邻边框重叠、首尾保留圆角，支持横向与纵向排列 |
| [15 Icon 图标](/projects/qswui/components/15-icon.html) | 通用字体图标容器，渲染 `<i>` 标签并传入图标字体类名（如 iconfont / remixicon）。组件本身不依 |
| [16 Input 输入框](/projects/qswui/components/16-input.html) | 文本输入控件，支持三档尺寸、多种原生类型、清除按钮、错误状态与前后置图标插槽 |
| [17 InputOtp 验证码输入](/projects/qswui/components/17-input-otp.html) | 验证码逐格输入组件，支持 Backspace 回退、方向键导航、粘贴自动分发与填满 done 回调 |
| [18 List 列表](/projects/qswui/components/18-list.html) | 单元格列表，以数组渲染标题与描述信息，支持图标、箭头、卡片式与可点击态 |
| [19 Loading 加载](/projects/qswui/components/19-loading.html) | 用于页面或区块的加载等待状态，提供旋转圆环与跳动圆点两种变体、三档尺寸 |
| [20 Login 登录](/projects/qswui/components/20-login.html) | 开箱即用的登录表单卡片，支持账号密码与手机验证码两种变体，内置表单校验与协议勾选 |
| [21 Modal 弹窗](/projects/qswui/components/21-modal.html) | 在遮罩层中展示对话框内容，支持 v-model 显隐、遮罩/ESC 关闭、滚动锁定与 Teleport 挂载 |
| [22 Navbar 导航栏](/projects/qswui/components/22-navbar.html) | 页面顶部导航容器，支持基础与居中两种布局，可通过插槽自定义品牌区与操作区 |
| [23 Pagination 分页](/projects/qswui/components/23-pagination.html) | 分页导航组件，通过 `v-model:current` 绑定当前页，支持数字页码、圆形按钮与简洁模式 |
| [24 Progress 进度条](/projects/qswui/components/24-progress.html) | 用于展示任务或操作的当前进度，支持四种语义色、三种高度与百分比标签 |
| [25 Radio 单选框](/projects/qswui/components/25-radio.html) | 用于在多个互斥选项中选择一个，通过 `value` 与 `v-model` 匹配判断选中态 |
| [26 Range 滑块](/projects/qswui/components/26-range.html) | 通过拖动滑块在给定区间内选择数值，支持步长、范围限制与禁用态。采用原生 `accent-color` 着色，跨引擎兼容且 |
| [27 Rating 评分](/projects/qswui/components/27-rating.html) | 用于星级评分场景，支持自定义最大星级、禁用态与键盘无障碍操作 |
| [28 Row 栅格行](/projects/qswui/components/28-row.html) | 24 栅格系统的行容器，配合 [Col 栅格列](/projects/qswui/components/09-col.html) 使用。`gutter` 控制列间水平 |
| [29 Select 选择器](/projects/qswui/components/29-select.html) | 下拉选择器，支持 v-model 绑定、选项禁用与点击外部自动收起 |
| [30 Skeleton 骨架屏](/projects/qswui/components/30-skeleton.html) | 在内容加载完成前展示占位图形，减少用户等待焦虑，支持文本、圆形、矩形三种形状与多行模式 |
| [31 Stat 统计数值](/projects/qswui/components/31-stat.html) | 用于展示关键指标数值，支持上升/下降/持平三种趋势状态与图标插槽 |
| [32 Stepper 步进器](/projects/qswui/components/32-stepper.html) | 数字输入控件，通过加减按钮调整数值，支持范围与步长限制、禁用态与方形/圆形两种外观 |
| [33 Steps 步骤条](/projects/qswui/components/33-steps.html) | 引导用户按流程完成任务的导航组件，支持水平/垂直方向与完成状态展示 |
| [34 Svg 图标](/projects/qswui/components/34-svg.html) | 通用 SVG 图标容器，支持三种数据源：**svg 标签字符串**（内联渲染，可动态着色）、**base64 数据 UR |
| [35 Switch 开关](/projects/qswui/components/35-switch.html) | 用于在两种互斥状态之间切换（开/关），支持三档尺寸、禁用态与标签 |
| [36 Table 表格](/projects/qswui/components/36-table.html) | 用于展示行列数据，支持斑马纹、边框与自定义单元格渲染 |
| [37 Tabs 标签页](/projects/qswui/components/37-tabs.html) | 内容分组切换组件，通过 `v-model` 绑定激活项，支持下划线、卡片与胶囊三种样式 |
| [38 Text 文本](/projects/qswui/components/38-text.html) | 通用文本展示组件，支持语义色、脱敏处理（手机号/姓名/银行卡/邮箱）、金额格式化与文本省略 |
| [39 Toast 轻提示](/projects/qswui/components/39-toast.html) | 全局轻提示组件，命令式 API（`showToast` / `clearToast` / `useToast`），支持六 |
| [40 Tooltip 文字提示](/projects/qswui/components/40-tooltip.html) | 悬停或聚焦时显示文字气泡，支持四个方向与五种主题色，纯 CSS 驱动无额外 JS 开销 |
| [41 Upload 上传](/projects/qswui/components/41-upload.html) | 文件选择控件，提供按钮与卡片两种变体，支持文件类型限制、多选与禁用 |
| [42 Vote 投票](/projects/qswui/components/42-vote.html) | 多选投票卡片，支持标题描述、选项多选与提交事件 |

### 部署运维

面向发布与自建，覆盖组件包、文档站、预览站与升级回滚。

| 文档 | 内容 |
| --- | --- |
| [01 构建与发布](/projects/qswui/deploy/01-build-and-publish.html) | `@qingshu/ui` library 构建链、产物清单、`files`/`exports`/`sideEffects` 配置、npm 发布要点 |
| [02 文档站与预览站部署](/projects/qswui/deploy/02-docs-and-preview-deploy.html) | docs 老站与 docs-new 新站构建、`build:site` 聚合、H5 同步、GitHub Pages 工作流 |
| [03 升级与回滚](/projects/qswui/deploy/03-upgrade-and-rollback.html) | 版本升级步骤、锁文件与构建产物一致性、回滚清单与验证、缓存清理 |

### 开发维护

面向组件库贡献者，覆盖架构、校验、测试与排障。

| 文档 | 内容 |
| --- | --- |
| [01 架构与数据流](/projects/qswui/dev/01-architecture.html) | workspace 构建单元与数据流、Vue SFC 组件与文档站/H5/MCP 派生链路 |
| [02 Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html) | `check-tokens.cjs` 与 `check-component-sync.cjs` 的基准、扫描范围、失败条件与修复 |
| [03 测试与 CI](/projects/qswui/dev/03-testing-and-ci.html) | MCP `test.mjs`、两条 GitHub Actions 工作流、门禁步骤与本地复现命令 |
| [04 故障排查](/projects/qswui/dev/04-troubleshooting.html) | 按症状给检查顺序：构建失败、token 违规、三处不一致、MCP 启动失败、文档站异常 |

### 开源协议

许可协议、版权归属与使用边界；协议名与原文地址按真实 LICENSE 取证。

| 文档 | 内容 |
| --- | --- |
| [开源协议与声明](/projects/qswui/license/PROJECT_NOTICE.html) | 采用的许可协议、版权归属、使用与分发边界、协议原文链接 |

## 推荐阅读路径

- **只想用组件**：[安装与引入](/projects/qswui/guide/01-getting-started.html) → [组件使用](/projects/qswui/guide/02-using-components.html) → [组件 API](/projects/qswui/reference/01-component-api.html)
- **要定制主题**：[换肤与暗色模式](/projects/qswui/guide/03-theming-and-dark-mode.html) → [Design Token 参考](/projects/qswui/reference/02-design-tokens.html)
- **要接入 AI 助手**：[MCP 服务器](/projects/qswui/reference/03-mcp-server.html) → [组件 API](/projects/qswui/reference/01-component-api.html)
- **要发布/自建站**：[构建与发布](/projects/qswui/deploy/01-build-and-publish.html) → [文档站与预览站部署](/projects/qswui/deploy/02-docs-and-preview-deploy.html)
- **要贡献组件**：[架构与数据流](/projects/qswui/dev/01-architecture.html) → [Token 合规与一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html) → [故障排查](/projects/qswui/dev/04-troubleshooting.html)

## 文档约定

- 本套文档面向 homepage 站点发布，规范见仓库根 `文档写作约定.md`；所有跨页链接写真实 `.html` 路径。
- 命令标注执行目录：未特别说明时，pnpm 脚本在仓库根 `qsw/ui` 执行，`--filter` 指定包的脚本同理。
- 版本以源码清单为唯一真源：仓库整体看根 `package.json` 顶层 `version`，组件库看 `packages/ui/package.json`，不沿用文档旧值。
- 组件数量、token 数量等会随开发变化，文中数值以取证时的源码为准；发现不符时先查 `check:sync` 与 `check-tokens.cjs` 的基准文件。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么有两套文档站（docs 与 docs-new）？</h4>
    <p><code>docs/</code> 是早期 TailUno 演示稿文档（标题 TailUno Component），<code>docs-new/</code> 是迁移到 <code>@qingshu/ui</code> 后按 token 体系重构的新站（42 组件、Token 设置面板、H5 预览）。当前主推 docs-new；<code>build:site</code> 构建的是 docs-new。老站保留供历史对照，新增组件只进 docs-new。</p>
  </div>
  <div class="faq-item">
    <h4>改一处组件，为什么 CI 要跑三个检查？</h4>
    <p>Token 合规（<code>lint:tokens</code>）、三处一致性（<code>check:sync</code>）、类型检查（<code>vue-tsc</code>）各管一件事，互相不可替代。详见[Token 合规与三处一致性校验](/projects/qswui/dev/02-token-and-sync-checks.html)。</p>
  </div>
  <div class="faq-item">
    <h4>这份文档和源码以谁为准？</h4>
    <p>以源码为准。文档只是对当时源码的取证描述，版本、组件数、token 默认值冲突时，一律回到 <code>package.json</code>、<code>src/index.ts</code> 与 <code>src/styles/</code> 核对。</p>
  </div>
</div>