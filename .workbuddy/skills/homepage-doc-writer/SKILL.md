---
name: homepage-doc-writer
description: 为 homepage 仓库（VitePress 项目主页与文档站）新增或升级一个项目的文档包：深度分析项目源码、在 docs/projects/项目id/ 生成详尽的总览页/依赖页/文档中心与四类文章、登记 theme/data/projects.js 与图标、构建并校验，使项目「放进 projects 即可访问」。支持三种模式：新建、老结构迁移到四类、四类结构增量更新；篇幅不设上限，取证到什么写什么。开源协议可由调用指令直接指定（优先级高于源码取证），也支持在刷新文档时单独更改协议。当用户说「为 demo 生成项目文档」「写详细些/写全/深入生成文档」「升级/刷新/迁移 qsm 的文档」「把项目文档改成四类结构」「按本项目规范生成 md」，或「按本项目规范根据最新源码刷新 demo 文档，源码在 X，添加协议 MIT」「按本项目规范根据最新源码刷新 demo 文档，源码在 X，更改协议为 MIT-2」这类带协议指定的话术时使用本 skill。
agent_created: true
---

# Homepage Doc Writer

## 用途

把一个新项目（例如 `demo`）从源码变成站点上可访问的文档包。产出不只是 md 文件，还包括**站点接入**所必需的数据登记、图标和构建验收；只写文章不登记 `projects.js` 的产出视为未完成。

**权威样板：`docs/projects/navpanel/`**。所有页面的 frontmatter、正文骨架、链接写法都照它来。详细规范维护在仓库根目录 `文档写作约定.md`，本文件负责执行顺序；两者冲突时以 `文档写作约定.md` 为准，再回头同步本文件。

### 详尽度硬要求（用户说「写详细」时优先执行）

**取证到什么写什么，篇幅不设上限；数量提示只是下限。** 不得以「对齐样板篇幅」「内容重复」「表达简洁」为由删减已取证事实；采到没写视为未完成，用户要求详细时主动展开并加篇目、不再确认详略。

**完整规则（事实利用率、深度维度、表格/链接/章节写全等七条）以 `文档写作约定.md` 第 4.0 节为唯一权威，此处不复述**；执行前必须读它。

## 模式判定（动手前先做）

收到请求先读 `theme/data/projects.js` 和目标目录 `docs/projects/<id>/`，按现状判定属于哪种模式，并把判定结果在动手前告知用户：

| 模式 | 判定条件 | 走哪段流程 |
| --- | --- | --- |
| **A 新建** | `projects.js` 无此 id，或 `docs/projects/<id>/` 不存在 | 下方「新建流程」第 1–6 步 |
| **B 结构升级** | 项目已存在，但文档是老结构：有 `index/client/server/deps` 等顶层子页，缺 `guide/reference/deploy/dev` 四类目录 | 下方「升级分支 B」 |
| **C 增量更新** | 项目已存在，且四类目录齐备（navpanel、已迁移过的 qsm 等） | 下方「升级分支 C」 |

判定有歧义（例如目标目录部分存在、或用户话术同时含「新增」和「升级」）时，先问用户确认，不要擅自选一条路。

## 输入契约

| 项 | 是否必需 | 处理 |
| --- | --- | --- |
| 项目 id（如 `demo`，小写英文短名） | 是 | 缺失时询问用户 |
| 源码位置（本地路径 / 仓库地址 / 用户提供的素材） | 是 | 缺失时询问用户，不要凭项目名臆测内容 |
| 协议指定（如「添加协议 MIT」「更改协议为 MIT-2」） | 否 | 一旦给出即为协议名权威来源，优先级高于源码取证；「添加」= 新建时带上协议，「更改」= 对已有项目走协议变更联动清单；未给出才按协议来源优先级从源码取证 |
| 文档范围 | 否 | 默认：总览 + 依赖页 + 文档中心 + 四类文章（每类至少一篇，按事实采集结果扩展）；详尽度按第 4.0 节，不设上限 |

若用户只给项目名没给源码位置，先问清楚再动手；若本地工作区里能唯一定位到同名项目目录，可先确认后继续。

## 产出清单（以 `demo` 为例）

```
docs/projects/demo/index.md              # 总览页（必须有）
docs/projects/demo/deps.md               # 第三方依赖页（必须有）
docs/projects/demo/README.md             # 文档中心：五类总索引（四类文章 + 开源协议）+ 阅读路径 + 约定
docs/projects/demo/guide/NN-slug.md      # 使用指南（必须有，至少一篇）
docs/projects/demo/reference/NN-slug.md  # 参考手册（必须有，至少一篇）
docs/projects/demo/deploy/NN-slug.md     # 部署运维（必须有，至少一篇）
docs/projects/demo/dev/NN-slug.md        # 开发维护（必须有，至少一篇）
docs/projects/demo/license/LICENSE       # 开源许可全文（必须有，默认 MIT，见第 3 步）
docs/projects/demo/license/PROJECT_NOTICE.md  # 开源协议与声明页（必须有，DocLayout 页）
docs/public/icons/demo.svg               # 图标，缺失时按站点风格生成
theme/data/projects.js                   # 新增/更新 demo 条目与 subprojects
theme/data/site.js                       # 可选：homeCategories / navCategories 归类
```

注意：样板项目 navpanel **没有**顶层子项目页；新项目照此办理，不另建 `<slug>.md`。老项目的顶层子页是历史形态，保持不动。

## 新建流程（模式 A）

### 第 1 步：读约定与样板

1. 读仓库根 `文档写作约定.md`。
2. 读 `theme/data/projects.js`，确认 `<id>` 是否已存在、字段格式与相邻项目写法。
3. 读 navpanel 样板四篇：`index.md`、`README.md`、`guide/01-getting-started.md`、`reference/01-api.md`。**尤其注意**：四类文章也用 `layout: DocLayout`，正文首行 `[← 返回 …]`，首标题 `##`。

### 第 2 步：分析源码，填事实表

复制 `assets/facts-sheet.md` 到工作记忆（**不要**复制到 `docs/`），逐项从源码取证。采集量决定文章详细度（口径见 `文档写作约定.md` 第 4.0 节）：不要只填标题级信息。

必查来源与采集点：

- 身份：`README`、`package.json` / `Cargo.toml` / `build.gradle.kts` / `gradle.properties` → 名称、描述、版本、技术栈、平台、链接。
- **版本号真源（硬约定）**：展示版本必须逐字取自源码清单文件，**打开读顶层 `version`**，不沿用文档旧值——
  - Android 项目读 `gradle.properties` 的 `QSC_VERSION_NAME`（构建真源优先，与 `package.json` 冲突时以它为准，如 qsc）；
  - 其余有 `package.json` 的项目读其**顶层** `version`（`devEngines.packageManager.version` 等嵌套字段是工具版本约束，不是产品版本）；
  - 无 `package.json` 的 Rust 项目读 `Cargo.toml` 的 `[package] version`。
  - 多构建单元各有版本时（如 qsm 客户端 1.1.5 / 服务端 `SERVER_VERSION` 1.1.6）分别写清，不互相覆盖。详见 `文档写作约定.md` 第 6.1 节。
- 构建单元：目录结构、构建脚本、CI → 模块划分、产物、构建/测试/打包命令（逐字抄）、每个单元职责与调用关系。
- 配置：配置定义文件、`.env.example`、CLI 帮助 → 变量名 / 键、默认值、取值范围、来源文件、是否需重启、配置间依赖。
- 行为：入口文件、路由/API 定义、服务层、数据模型 → 每个接口的路径方法参数响应、每个流程的触发→处理→结果、数据落点、缓存、并发/事务、失败分支与错误码。
- 边界与安全：监听地址、认证方式、明文开关、签名校验、路径白名单、限流、长度/大小上限、已知限制、常见误解。
- 部署运维：compose / systemd / 反代 / 安装脚本 / 升级回滚逻辑 → 端口映射、数据卷、命令、备份清单、回滚验证。
- 开发维护：测试文件、CI  stages、日志与错误字符串、故障相关代码 → 测试命令、排障症状→检查命令→处理办法。
- 依赖：锁文件 → 全部直接依赖的版本、SPDX 协议、用途、许可风险。
- 所有无法取证的项写「待确认」，并在最终交付说明里列出。**禁止用常识补空**：取不到就标注，不要凭经验编造。

### 第 3 步：生成文章

**先按四类归位**：所有专题文章必须放进固定四类目录，每类至少一篇——

| 类别 | 目录 | 回答什么 | 标准主题 |
| --- | --- | --- | --- |
| 使用指南 | `guide/` | 怎么用起来、用顺手 | 安装启动 / 账号 / 日常操作 / 设置 / 共享 |
| 参考手册 | `reference/` | 查参数、接口、字段、限制 | API / 配置 / 数据模型 / 脚本 / 安全 / 限制与错误 |
| 部署运维 | `deploy/` | 怎么装、配、升级回滚 | Docker / systemd / 反代 HTTPS / 备份回滚 |
| 开发维护 | `dev/` | 代码结构、构建、测试、排障 | 架构 / 构建 / 测试 CI / 故障排查 |

主题菜单与写作重点见 `references/category-map.md`；建议主题是最低集合，事实表覆盖了更多主题就新增文章。文件名 `NN-短英文.md`，类内从 `01` 连续编号。某类确实不适用时先向用户确认，不得静默省略。

**开源协议目录 `license/`（必需，固定两个文件，不参与 NN 编号）**：与四类专题并列，但它是许可法律文本而非专题文章，文件名固定、不走 `NN-slug` 编号：

| 文件 | 来源与处理 | 要点 |
| --- | --- | --- |
| `license/LICENSE` | **指令指定了协议就按指定协议取全文**（标准协议用权威全文，`MIT-2` 等自定义名若取不到全文则放占位说明并标注待补）；否则先看目标项目源码仓库根目录有没有 `LICENSE`：有则逐字复制过来；没有则用 `assets/LICENSE.tpl` 生成 MIT 默认全文（替换年份与版权所有者），并在交付说明里提示用户核对/补充真实许可 | 原样保留英文法律文本，不套 DocLayout、不写 frontmatter、不放站内链接 |
| `license/PROJECT_NOTICE.md` | 目标源码有同名文件则复制后按本站规范改写；没有则用 `assets/PROJECT_NOTICE.md.tpl` 起草 | **是 DocLayout 页**：`layout: DocLayout` + `sidebar: false` + `parent` + `icon` + 首行返回链接、首标题 `##`；协议名按「指令指定优先，否则按真实 `LICENSE`」取证，版权/边界按 `LICENSE` 取证，不得编造；「协议原文」章节放 opensource.org 等原文外链，并用代码片段导入 `<<< @/projects/<id>/license/LICENSE` 把 `LICENSE` 全文渲染进页面（唯一数据源，不复制正文） |

**协议信息来源优先级（指令指定最高）**：**调用指令显式给出的协议名**（如「添加协议 MIT」「更改协议为 MIT-2」）> 目标项目仓库 `LICENSE` > 仓库 README 的 License 段 > `package.json` 的 `license` 字段 > `Cargo.toml` 的 `license`；都没有才用 MIT 默认并在交付说明标注待确认。指令一旦指定协议，即以它为准，源码取到的协议不得覆盖。

**调用指令直接指定协议时**：区分两种话术——「**添加**协议 X」＝新建项目时协议取 X，按 X 生成 `LICENSE` 全文与协议声明页（无需等源码取证）；「**更改**协议为 X」＝对已存在项目走下方「更改协议联动清单」。协议名照用户原文写入 `openSource.license`（含 `MIT-2` 这类自定义名），不擅自规范化成标准 SPDX 名。协议全文按指定协议生成：标准协议（MIT/Apache-2.0/GPL-3.0 等）用对应权威全文；`LICENSE.tpl` 仅兜底 MIT，其他协议的全文若源码与目标仓库都取不到，用占位说明并在交付说明标注「协议全文待补」，不得编造法律条文。声明页的协议名、版权、原文外链均按指定协议同步，原文链接指向该协议官方页（取不到就留空并在交付说明标注）。

**开源配置写在 projects.js 每个项目上**：在 `theme/data/projects.js` 的项目条目加 `openSource: { license, notice }`（`license` = 协议名如 MIT，`notice` = 声明文字如「仅供开发学习使用」）。这是开源功能的总开关：项目**有 `openSource` 字段**才在 Hero 显示状态灯芯片、才在 `config.mjs` 左树显示「开源协议」分组、才要求 `license/` 目录；三者条件一致，不要只看其中一处。

**协议名跳站内、原文留页内**：芯片上的协议名链接由组件自动拼成 `/projects/<id>/license/PROJECT_NOTICE.html`，点击跳到本站协议声明页（不再跳外部原文、也没有 `licenseUrl` 配置项）；协议原文（如 opensource.org 的 MIT 文本）写在 `license/PROJECT_NOTICE.md` 的「协议原文」章节里，作为页内链接。协议声明页还用 VitePress 代码片段导入 `<<< @/projects/<id>/license/LICENSE`（`@` 指向 docs 根目录，**不带** `docs` 前缀）把同目录 `LICENSE` 全文渲染进页面——`LICENSE` 是唯一数据源，页面不复制正文，改协议只改 `LICENSE` 一处。这样从芯片到协议页、页内原文链接与协议全文形成闭环。

**组件库项目可选第五类 `components/`**：项目本身是组件库、且每个组件都有独立 API/示例需要成篇时，把组件逐篇放进 `components/NN-组件名.md`（从 `01` 连续编号，不混进 `reference/`）。这是可选类：只在目录存在时校验器才纳入覆盖/编号/详尽度检查，普通项目不建该目录。`config.mjs` 的 `SUBDIR_LABELS` 需加 `components: '组件'`；README 加「组件」分类表、index 导航加「组件」首篇链接。**组件页默认写成静态参考**：给出 Props / Events / Slots、类型定义、可复制示例与源码形态覆盖，并在返回链接后标注「权威源」——指向上游仓库的组件源码路径（如 `docs-new/components/<组件>.md`）与权威文档站地址。**不要在本站复制上游的预览机制**：局部 `<script setup>` 预览组件 + `.preview/` + iframe demo 静态产物会在上游重建后过期，且缺内联示例与真机扫码，是不完整副本；动态预览、可交互示例、真机扫码应留在上游文档站，本站用外链指引：默认给文档站首页 + 站内「组件」导航（可部署状态未知时最稳）；**用户确认上游会部署且给出规范路径后，改为每篇直达上游组件页**（如 `https://<官方站>/components/<slug>`，slug 与本站文件名、demo 路由一致，遵循上游 `cleanUrls` 是否带 `.html`），并在开发维护篇记录本地启动方式（如 `vitepress dev docs-new` 的实际端口）供维护者核对。直链维护代价：上游改路径需同步更新。若用户明确要求站内预览，先确认产物同步策略与维护责任再实现。

**多应用项目（多个 bin / exe / 独立服务）按 `文档写作约定.md` 第 4.6 节拆篇**：每个维护中的应用在 `guide/` 下单独一篇完整专题（入口/参数/用法/验证/机制/排障），共性配置与参数总表留 `reference/`、多应用总览与协作机制留 `dev/01-architecture.md`，已搁置应用不单独成篇只在架构篇说明。不要按功能把多个应用挤进一篇，也不要把单个应用再拆成四类各一篇；`subprojects` 仍一律 `[]`。

按类型取模板起草，替换全部 `{{...}}` 占位符。模板只给骨架，按 `文档写作约定.md` 第 4.0 节展开（数量提示是下限）：

| 文章 | 模板 | 要点（写全，不止示例条目） |
| --- | --- | --- |
| 总览 | `assets/overview.md.tpl` | `DocLayout` + 六行文档导航（文档中心 + 四类 + 开源协议）+ 整体架构 + 部署方式速览 + 首次使用 + FAQ；多个构建单元的职责与数据流逐项写清 |
| 依赖 | `assets/deps.md.tpl` | 表格四列 `库 / 版本 / 协议 / 用途`；按构建单元与 `####` 分节；每个单元的全部依赖逐条列全，版本取自锁文件 |
| 文档中心 | `assets/readme.md.tpl` | 五类分类表（四类文章 + 开源协议，链接全部文章）+ 推荐阅读路径 + 文档约定 + FAQ；不写产品定位 |
| 四类文章 | `assets/topic.md.tpl` | **同为 `DocLayout`** + `parent` + 首行返回链接；主链 介绍 → 核心特性 → [使用场景] → [快速上手] → [配置] → 注意事项；用 `###` 展开子主题、表格列全数据 |
| 许可全文 | `assets/LICENSE.tpl` | MIT 默认全文，替换年份/版权所有者；目标源码有真实 `LICENSE` 则优先逐字复制，本模板仅兜底 |
| 协议声明页 | `assets/PROJECT_NOTICE.md.tpl` | **DocLayout 页** + `parent` + 首行返回链接；协议名/版权/边界按真实 `LICENSE` 取证；「协议原文」章节放原文外链，并用 `<<< @/projects/<id>/license/LICENSE` 把协议全文渲染进页（芯片协议名已跳本页，不再外跳原文） |

所有页面正文首标题都是 `##`，不得出现 `#`；提示块用 `::: tip` 或 `tip-<id>`，**不用 `<Tip>`**。跨页链接写真实 `.html` 路径。

**起草后逐篇核对事实表**：把采集到的条目逐条对照成品，缺哪条补哪条；确认没有「采到了却没写进去」的内容后再进入第 4 步。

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

2. 左树/右目录由 `config.mjs` 构建期扫描 `docs/projects/<id>/` 自动生成（顶层子页 + 四类子目录 + `license/` 分组，取 frontmatter `title` 命名、取 `##` 生成右目录），**新文章无需登记** `subprojects`；`subprojects` 只用于首页卡片子项，依赖页固定 `/projects/<id>/deps.html` 也无需登记。无顶层子页时 `subprojects: []`。
3. `index.md` 的「文档导航」表写六行：文档中心 + 四类首篇 + 开源协议；`README.md` 内用五类分类表汇总全部文章与协议页。
4. `docs/.vitepress/config.mjs` 的 `SUBDIR_LABELS` 必须含 `license: '开源协议'`，否则左树把该目录显示为裸 `license`。这是接入新项目的连带配置，不算迁就文章；其余导航仍自动取数据源，不手写。
5. 图标缺失时生成 `docs/public/icons/demo.svg`：站点风格为 `viewBox="0 0 64 64"`、`fill="none"`、`stroke="#22d3ee"`、`stroke-width="3"`、圆角端点，辅助线用 `#94a3b8` / `2.5`。
6. 首页顶栏筛选靠 `theme/data/ui-state.js` 的 `matchType()` 匹配 `type` 字段：`桌面` / `Web` / `移动` / `工具|命令行|Library`；`type` 写法不匹配时项目只在「全部」出现。
7. `theme/data/site.js` 的 `homeCategories` / `navCategories` 为可选归类，需要时把 `demo` 加进对应 `ids`。要显示开源芯片与左树「开源协议」分组，在 `projects.js` 的 demo 条目加 `openSource: { license, notice }`（不加则 Hero 无芯片、左树无该分组、校验器也不要求 license 目录）。
8. 不删除仍登记在 `projects.js` 里的旧页面。
9. **新增项目会使首页图标数量 +1，必须确认首页散点坐标能容纳新项目**。`theme/components/HomeContent.vue` 的图标坐标必须由 `scatterPoints` 动态分配（前 N 个手绘坐标 + 超出项从网格挑空位），**不得**用 `scatter[i % scatter.length]` 取模复用（项目数超过坐标数时图标完全重叠）或裸 `scatter[i]`（越界触发 SSR `Cannot read properties of undefined`）。校验器每次校验都会全局检查这条；新增项目后若构建报首页 SSR 错误或图标重叠，按此改成动态分配，属于「接入站点必需的连带修复」，不算迁就文章的主题改动。

### 第 5 步：校验

```bash
python .workbuddy/skills/homepage-doc-writer/scripts/validate_docs.py demo
npm run docs:build
```

校验脚本检查：登记与字段、必需文件、frontmatter（总览/依赖/**四类文章**的 `DocLayout`/`parent`/首行返回链接）、图标、子页路径、四类目录与 README 文档中心、站内 `.html` 链接、模板占位符残留、构建产物。除上述基础项外，还逐项检查：

- **开源协议目录**：**仅当 `projects.js` 该项目条目有 `openSource` 字段时**才要求 `license/LICENSE` + `license/PROJECT_NOTICE.md` 存在，且 `README.md` 含 `license/` 分类入口、`index.md` 含 `license/` 导航链接（与 Hero 芯片、左树分组显示条件一致）；无 `openSource` 则整项跳过。后者按 DocLayout 页校验（`layout`/`sidebar`/`parent`/`icon`/首行返回链接），且须含代码片段导入 `<<< @/projects/<id>/license/LICENSE` 把协议全文渲染进页；但**不参与** NN 编号与详尽度下限（固定文件名、法律文本）；

- **版本一致性**：`projects.js` 的 `version` 与 `index.md` frontmatter 一致，且须等于源码版本真源；
- **链接值冲突**：`github` / `download` / `website` 在 `projects.js` 与 `index.md` frontmatter **按需独立填写**，单边留空合法（详情页按钮读 frontmatter、首页卡片读 projects.js，无值即不显示）；仅当两处都有值且值不同时报 FAIL；
- **README 覆盖率**：README「文档分类」章节须链接全部文章（推荐阅读路径不计数）；
- **文章编号连续**：每类目录下 `NN-slug.md` 的编号须为 1..N，无跳号；
- **dist 一致性**：dist 产物与源码一一对应，检测 `emptyOutDir: false` 导致的旧产物残留；
- **Vue 解析风险**：裸 `<Tag>`、裸 `{{...}}`、未注册的 `<Tip>`——扫描**全部 md（含 deps.md / index.md）**，`<Tip>` 已无白名单；
- **编码乱码**：全部 md 扫描 UTF-8/Latin-1 双重编码乱码（UTF-8 中文被误按 Latin-1 解码再存盘）；命中 C1 控制字符即报，正常中文文档不会触发；
- **详尽度下限**：四类文章（及存在的 `components/` 组件类）每篇 `##`≥4、表格≥1、行数≥60、含「注意事项」章节；
- **首页图标散点（全局检查）**：`HomeContent.vue` 图标坐标须为 `scatterPoints` 动态分配，不得 `scatter[i % ...]` 取模复用或裸 `scatter[i]`，否则新增项目会重叠 / SSR 崩溃。

任何 `[FAIL]` 都必须修完再交付；构建产物缺失时先跑构建再复验。校验旧项目（四类结构尚未建立）时加 `--legacy`。

#### 批量写入的字面安全（防乱码 / 防行尾污染）

用脚本批量改写 md 时，曾出现「UTF-8 中文被按 Latin-1 解码后重新存盘」的双重编码乱码（中文变成 Latin-1 字母加控制字符的错字），以及 CRLF 文件被改成 LF 导致全量 diff。三条硬规则：

1. **文件 I/O 一律显式 `encoding="utf-8"`**——`read_text` / `write_text` / `open` 都要带，不依赖系统默认编码（Windows 默认 gbk 会把 UTF-8 字节读错）；
2. **只改局部时用字节级读写**——`open(path, "rb")` 读 bytes、按 `b"\n"` 切分、只替换命中行的 `bytes`，再 `open(path, "wb")` 写回。这样编码与行尾（CRLF/LF）都不被碰，diff 干净；
3. **禁止无意义的 `encode()/decode()` 链**——尤其不要把已解码的文本再 `.encode("utf-8").decode("latin-1")`。确需转码时先验证可逆：`s.encode("latin-1").decode("utf-8")` 应还原出原文。

写完后跑校验脚本，乱码检查会兜底捕获（见上方「编码乱码」项）。

### 第 6 步：交付说明

列出：新增/修改文件清单、`projects.js` 登记变更、校验与构建结果、待确认项。不得只回复「已完成」。

## 升级分支 B：老结构 → 四类结构

适用：项目文档仍是老的顶层子页形态（`index/client/server/deps` 等）。这是页面增删级改动，**动手前先按下面三项跟用户确认，已在话术中交代的不再重复问**：

| 决策点 | 选项 | 默认 |
| --- | --- | --- |
| 旧页处置 | 备份后删除 / 原地保留 / 覆盖 | 备份后删除 |
| 源码范围 | 多源码合并为一个文档包 / 拆成多个独立项目 | 合并为一个包 |
| 旧页归属 | 备份目录放仓库根 `_archive/` | 放 `_archive/<id>-docs-legacy/` |

确认后按序执行：

1. **备份**：用 `git mv` 把旧页移到 `_archive/<id>-docs-legacy/`（必须在 `docs/` 外，否则会被 VitePress 发布）。git 记为 rename，保留历史。
2. **重新取证**：复用旧页里已核实的内容，同时按新建流程第 2 步从源码复核——版本、端口、API、依赖一律以源码为真源，取不到的写「待确认」。**内容重组自旧页，不凭空编造。**
3. **生成四类文档包**：按「产出清单」写 `index.md` / `deps.md` / `README.md` + `guide/reference/deploy/dev` 四类文章，写法照样板四篇。
4. **更新 `projects.js`**：顶层子页已删则 `subprojects: []`；其余字段（图标、version、描述）只在取证发现变化时改。图标沿用现有的，缺失才生成。
5. **清残留**：`config.mjs` 设了 `emptyOutDir: false`，删掉的旧页其构建产物仍留在 dist。删除整个 `docs/.vitepress/dist` 再重建，确认无 `client.html` / `server.html` 等旧产物与旧 chunk。
6. **校验交付**：跑不带 `--legacy` 的校验脚本 + `npm run docs:build`，按第 6 步列改动清单、待确认项。

## 升级分支 C：四类结构增量更新

适用：项目已有齐备的四类目录（navpanel、已迁移过的 qsm 等），只是源码变了要同步文档。这类改动**不删页、不改结构**，但同样要先定范围：

| 决策点 | 选项 | 默认 |
| --- | --- | --- |
| 更新范围 | 全量重扫 / 只改变化篇目 | 只改变化篇目 |
| 变化依据 | 用户指定 / 从源码 diff 推断 | 从源码取证后列出变化点给用户确认 |

确认后按序执行：

1. **读现状**：读 `文档写作约定.md` + 样板，再读目标项目现有 `README.md` 与相关类文章，摸清已写了什么。
2. **重新取证**：从源码复核身份、版本、API、配置、依赖、行为，列出与现有文档的差异清单，请用户确认要改哪些。
3. **定点改写**：只改确认过的文章，沿用其 frontmatter（`DocLayout` / `parent` / 返回链接）与 `##` 主链骨架；事实以源码为准，取不到的写「待确认」。新增主题按 `NN-slug.md` 追加，不改既有编号。
4. **同步关联页**：变化涉及全局事实时，连带更新 `index.md`（部署速览、版本）、`deps.md`（版本/协议）、`README.md`（文章清单）、`projects.js` 的 `version`。不涉及时不动。`github` / `download` / `website` 按需独立填写、单边留空合法，不强制连带同步；只有两处都有值时才需保持一致（否则校验报「链接值冲突」）。
5. **校验交付**：跑不带 `--legacy` 的校验脚本 + `npm run docs:build`，按第 6 步列改动清单、待确认项。**不删 dist**（无删页，不需清残留）。

### 分支 C 专项：调用指令要求「更改协议」

当话术含「更改协议为 X」「把协议改成 X」（如 `更改协议MIT-2`）时，这是**协议变更**，不是普通源码刷新。协议是跨文件的全局事实，必须一次改全下列**五处**，漏一处即未完成：

| # | 位置 | 改成什么 |
| --- | --- | --- |
| 1 | `theme/data/projects.js` 该项目条目的 `openSource.license` | 改为 X（协议名照用户原文，含 `MIT-2` 等自定义名，不擅自规范化）；`notice` 不动 |
| 2 | `license/LICENSE` | 换成 X 的协议全文（标准协议用权威全文，取不到则放占位说明并标注待补，不得编造法律条文） |
| 3 | `license/PROJECT_NOTICE.md` | 「介绍」的开源协议项、「核心特性」的许可类型、`## 使用与分发` 表格及说明里的协议名全部改为 X；「协议原文」外链改指向 X 的官方页；首行返回链接、`<<< @/projects/<id>/license/LICENSE` 导入行保持不变 |
| 4 | `index.md` / `deps.md` 正文 | 若提到旧协议名则同步替换（含 `README.md` 若有）；未提到则不动 |
| 5 | 构建产物 | 因无删页，**不删 dist**，`npm run docs:build` 覆盖更新即可 |

改协议时源码照常重新取证其他事实，但**协议名以指令为准**，源码里取到的 license 不得反向覆盖。若该项目原本没有 `openSource` 字段（首次添加协议），按第 3 步新建 `license/` 两文件 + 第 4 步接入（含 README 分类入口、index 导航、图标与首页散点复核），不套本联动清单的「替换」语义而是「新增」。最后按第 6 步列出这五处的改动清单。

## 边界

- 不修改主题实现（`theme/` 下组件与 SCSS）和 `.cnb.yml` 来迁就文章。**唯一例外**：新增项目导致首页图标数超过 `HomeContent.vue` 散点坐标数而重叠/SSR 崩溃时，必须把坐标分配改成 `scatterPoints` 动态挑空位（见第 4 步第 8 条）——这是接入新项目的连带修复，不是迁就文章。
- 不在 `docs/` 内留下备份目录或草稿文件——会被 VitePress 发布成页面。
- 不用模板原文充当成品；所有占位符必须替换。
- 不以「对齐样板 / 保持简洁 / 内容重复」为由压缩或删减已取证内容（详尽度口径见 `文档写作约定.md` 第 4.0 节）。
- 目标项目源码与文档站是两个仓库时，只在本文档站写文章，不改动目标项目源码。
- 升级时先确认模式与决策点再动手；涉及删页的改动（模式 B）必须先备份。
- 同步更新（`npm run docs:build`）后，若删除过页面必须清空 dist 重建，避免 `emptyOutDir: false` 留下旧产物。
