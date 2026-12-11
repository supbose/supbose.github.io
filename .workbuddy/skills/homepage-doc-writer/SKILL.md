---
name: homepage-doc-writer
description: 为 homepage 仓库（VitePress 项目主页与文档站）新增一个项目的完整文档包：分析项目源码、在 docs/projects/项目id/ 生成总览页/依赖页/文档中心与四类文章、登记 theme/data/projects.js 与图标、构建并校验，使新项目「放进 projects 即可访问」。当用户说「为 demo 生成项目文档」「新增一个项目页面」「按本项目规范生成 md」时使用本 skill。
agent_created: true
---

# Homepage Doc Writer

## 用途

把一个新项目（例如 `demo`）从源码变成站点上可访问的文档包。产出不只是 md 文件，还包括**站点接入**所必需的数据登记、图标和构建验收；只写文章不登记 `projects.js` 的产出视为未完成。

**权威样板：`docs/projects/navpanel/`**。所有页面的 frontmatter、正文骨架、链接写法都照它来。详细规范维护在仓库根目录 `文档写作约定.md`，本文件负责执行顺序；两者冲突时以 `文档写作约定.md` 为准，再回头同步本文件。

## 输入契约

| 项 | 是否必需 | 处理 |
| --- | --- | --- |
| 项目 id（如 `demo`，小写英文短名） | 是 | 缺失时询问用户 |
| 源码位置（本地路径 / 仓库地址 / 用户提供的素材） | 是 | 缺失时询问用户，不要凭项目名臆测内容 |
| 文档范围 | 否 | 默认：总览 + 依赖页 + 文档中心 + 四类文章（每类至少一篇） |

若用户只给项目名没给源码位置，先问清楚再动手；若本地工作区里能唯一定位到同名项目目录，可先确认后继续。

## 产出清单（以 `demo` 为例）

```
docs/projects/demo/index.md              # 总览页（必须有）
docs/projects/demo/deps.md               # 第三方依赖页（必须有）
docs/projects/demo/README.md             # 文档中心：四类总索引 + 推荐阅读路径 + 文档约定
docs/projects/demo/guide/NN-slug.md      # 使用指南（必须有，至少一篇）
docs/projects/demo/reference/NN-slug.md  # 参考手册（必须有，至少一篇）
docs/projects/demo/deploy/NN-slug.md     # 部署运维（必须有，至少一篇）
docs/projects/demo/dev/NN-slug.md        # 开发维护（必须有，至少一篇）
docs/public/icons/demo.svg               # 图标，缺失时按站点风格生成
theme/data/projects.js                   # 新增/更新 demo 条目与 subprojects
theme/data/site.js                       # 可选：homeCategories / navCategories 归类
```

注意：样板项目 navpanel **没有**顶层子项目页；新项目照此办理，不另建 `<slug>.md`。老项目的顶层子页是历史形态，保持不动。

## 工作流

### 第 1 步：读约定与样板

1. 读仓库根 `文档写作约定.md`。
2. 读 `theme/data/projects.js`，确认 `<id>` 是否已存在、字段格式与相邻项目写法。
3. 读 navpanel 样板四篇：`index.md`、`README.md`、`guide/01-getting-started.md`、`reference/01-api.md`。**尤其注意**：四类文章也用 `layout: DocLayout`，正文首行 `[← 返回 …]`，首标题 `##`。

### 第 2 步：分析源码，填事实表

复制 `assets/facts-sheet.md` 到工作记忆（**不要**复制到 `docs/`），逐项从源码取证：

- 身份：`README`、`package.json` / `Cargo.toml` / `build.gradle.kts` → 名称、描述、版本、技术栈、平台、链接。
- 构建单元：目录结构、构建脚本、CI → 模块划分、产物、命令。
- 行为：入口文件、配置定义、路由/API → 核心特性、典型流程、默认值、安全边界。
- 依赖：锁文件 → 版本、SPDX 协议、许可风险。
- 所有无法取证的项写「待确认」，并在最终交付说明里列出。

### 第 3 步：生成文章

**先按四类归位**：所有专题文章必须放进固定四类目录，每类至少一篇——

| 类别 | 目录 | 回答什么 | 标准主题 |
| --- | --- | --- | --- |
| 使用指南 | `guide/` | 怎么用起来、用顺手 | 安装启动 / 账号 / 日常操作 / 设置 / 共享 |
| 参考手册 | `reference/` | 查参数、接口、字段、限制 | API / 配置 / 数据模型 / 脚本 / 安全 / 限制与错误 |
| 部署运维 | `deploy/` | 怎么装、配、升级回滚 | Docker / systemd / 反代 HTTPS / 备份回滚 |
| 开发维护 | `dev/` | 代码结构、构建、测试、排障 | 架构 / 构建 / 测试 CI / 故障排查 |

主题菜单与写作重点见 `references/category-map.md`。文件名 `NN-短英文.md`，类内从 `01` 连续编号。某类确实不适用时先向用户确认，不得静默省略。

按类型取模板起草，替换全部 `{{...}}` 占位符：

| 文章 | 模板 | 要点 |
| --- | --- | --- |
| 总览 | `assets/overview.md.tpl` | `DocLayout` + 五行文档导航（文档中心 + 四类）+ 整体架构 + 部署方式速览 + 首次使用 + FAQ |
| 依赖 | `assets/deps.md.tpl` | 表格四列 `库 / 版本 / 协议 / 用途`；按构建单元与 `####` 分节；版本取自锁文件 |
| 文档中心 | `assets/readme.md.tpl` | 四类分类表（链接全部文章）+ 推荐阅读路径 + 文档约定 + FAQ；不写产品定位 |
| 四类文章 | `assets/topic.md.tpl` | **同为 `DocLayout`** + `parent` + 首行返回链接；主链 介绍 → 核心特性 → [使用场景] → [快速上手] → [配置] → 注意事项 |

所有页面正文首标题都是 `##`，不得出现 `#`；提示块用 `::: tip` 或 `tip-<id>`，**不用 `<Tip>`**。跨页链接写真实 `.html` 路径。

### 第 4 步：接入站点（关键，不能省）

1. 在 `theme/data/projects.js` 的 `projects` 数组追加一条，字段照抄相邻条目结构：

```js
{
  id: 'demo', name: 'Demo', fullName: '演示项目',
  desc: '一句话描述',
  tags: ['桌面端', 'Windows', 'Rust'], accent: 'var(--accent-fixed)',
  icon: '/icons/demo.svg',
  github: 'https://cnb.cool/.../demo', download: '', website: '', version: 'v0.1.0',
  detailTitle: '演示项目 (Demo)', tagline: '一句话价值描述',
  subprojects: [],
  iconBg: 'linear-gradient(135deg, var(--tag-blue-g1), var(--tag-blue-g2))',
  platform: 'Windows x64', type: '桌面应用', lang: 'Rust',
}
```

2. 左树/右目录由 `config.mjs` 构建期扫描 `docs/projects/<id>/` 自动生成（顶层子页 + 四类子目录分组，取 frontmatter `title` 命名、取 `##` 生成右目录），**新文章无需登记** `subprojects`；`subprojects` 只用于首页卡片子项，依赖页固定 `/projects/<id>/deps.html` 也无需登记。无顶层子页时 `subprojects: []`。
3. `index.md` 的「文档导航」表写五行：文档中心 + 四类首篇；`README.md` 内用四类分类表汇总全部文章。
4. 图标缺失时生成 `docs/public/icons/demo.svg`：站点风格为 `viewBox="0 0 64 64"`、`fill="none"`、`stroke="#22d3ee"`、`stroke-width="3"`、圆角端点，辅助线用 `#94a3b8` / `2.5`。
5. 首页顶栏筛选靠 `theme/data/ui-state.js` 的 `matchType()` 匹配 `type` 字段：`桌面` / `Web` / `移动` / `工具|命令行|Library`；`type` 写法不匹配时项目只在「全部」出现。
6. `theme/data/site.js` 的 `homeCategories` / `navCategories` 为可选归类，需要时把 `demo` 加进对应 `ids`。
7. 不删除仍登记在 `projects.js` 里的旧页面；不改 `config.mjs`（侧边栏与文档树均自动取数据源）。

### 第 5 步：校验

```bash
python .workbuddy/skills/homepage-doc-writer/scripts/validate_docs.py demo
npm run docs:build
```

校验脚本检查：登记与字段、必需文件、frontmatter（总览/依赖/**四类文章**的 `DocLayout`/`parent`/首行返回链接）、图标、子页路径、四类目录与 README 文档中心、站内 `.html` 链接、模板占位符残留、构建产物。任何 `[FAIL]` 都必须修完再交付；构建产物缺失时先跑构建再复验。校验旧项目（四类结构尚未建立）时加 `--legacy`。

### 第 6 步：交付说明

列出：新增/修改文件清单、`projects.js` 登记变更、校验与构建结果、待确认项。不得只回复「已完成」。

## 边界

- 不修改主题实现（`theme/` 下组件与 SCSS）和 `.cnb.yml` 来迁就文章。
- 不在 `docs/` 内留下备份目录或草稿文件——会被 VitePress 发布成页面。
- 不用模板原文充当成品；所有占位符必须替换。
- 目标项目源码与文档站是两个仓库时，只在本文档站写文章，不改动目标项目源码。
