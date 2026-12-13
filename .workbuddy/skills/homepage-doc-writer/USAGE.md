# homepage-doc-writer 详细使用说明

这份文档面向**使用者**：讲清楚这个 skill 是什么、怎么调用、每种情况会发生什么、你会拿到什么、出问题去哪查。

先分清本目录几个文件的分工，避免改错地方：

| 文件 | 面向谁 | 作用 |
| --- | --- | --- |
| `SKILL.md` | AI（机器可读，带 frontmatter） | 执行流程与规则的入口，决定 AI 按顺序做什么 |
| `README.md` | 人（速查） | 一句话用法、产出清单、校验命令、维护约定 |
| **本文件 `USAGE.md`** | 人（教程） | 完整调用流程、逐项提示、三种模式、协议处理、话术示例、避坑 |
| 仓库根 `文档写作约定.md` | 人 + AI（规范权威） | 写作规范的唯一权威来源，与 `SKILL.md` 冲突时以它为准 |
| `docs/projects/navpanel/` | 人 + AI（样板） | 所有页面 frontmatter、骨架、链接写法的权威样板 |

> 本目录位于 `.workbuddy/skills/`，是**项目级 skill**：只在 homepage 工作区生效，不会发布到站点，也不会外发到 GitHub（`.cnb.yml` 的同步 `exclude` 含 `.workbuddy/`）。

---

## 1. 这个 skill 解决什么问题

把一个新项目从「一堆源码」变成站点上「可访问的文档包」。它的产出不只是几篇 md，还包括站点接入所必需的数据登记、图标和构建验收。

**只写文章、不登记 `projects.js` 视为未完成**——页面存在但导航不到。记住这条，就不会误解它的交付标准。

它能做三件事：

1. **新建**：给一个项目 id + 源码位置，产出完整文档包并接入站点。
2. **结构升级**：把老结构（`index/client/server/deps`）文档迁移到四类结构。
3. **增量更新**：源码变了，定点刷新已有四类文档的对应篇目。

开源协议可以随调用指令直接指定（「添加协议 MIT」「更改协议 MIT-2」），协议名以指令为准，优先级高于从源码取证。

---

## 2. 如何触发

有两种方式，效果一样。

### 2.1 显式调用

在对话里直接 `@skill:homepage-doc-writer`，再用自然语言说要做什么。

### 2.2 隐式话术（写在 description 里的触发词）

不需要 `@`，只要话术命中这些说法，skill 就会加载：

- 「为 demo 生成项目文档」「按本项目规范生成 md」
- 「写详细些 / 写全 / 深入生成文档」
- 「升级 / 刷新 / 迁移 qsm 的文档」「把项目文档改成四类结构」
- 「按本项目规范根据最新源码刷新 demo 文档，源码在 X，添加协议 MIT」
- 「按本项目规范根据最新源码刷新 demo 文档，源码在 X，更改协议为 MIT-2」

---

## 3. 两种调用姿势：一次给全 vs 逐项提示

### 3.1 一次给全（熟练用户）

把关键信息一次说完，AI 直接开工：

> 按本项目规范，为 `demo` 生成项目文档，源码在 `E:/projects/demo`，添加协议 MIT，写详细些。

### 3.2 逐项提示（推荐新手，或懒得记话术时）

你**只说一句**「用 homepage-doc-writer 写个文档」，AI 会像填表一样逐项提示你，不会凭项目名臆测内容。四项输入如下：

| 顺序 | 项目 | 必需 | 说明 | 示例 |
| --- | --- | --- | --- | --- |
| ① | 项目 id | 是 | 小写英文短名，决定 `docs/projects/<id>/` 与路由 | `demo` |
| ② | 源码位置 | 是 | 本地路径 / 仓库地址 / 素材 | `E:/projects/demo` |
| ③ | 开源协议 | 否 | 如 `MIT`、`MIT-2`；不填就从源码 `LICENSE` 取证，取不到用 MIT 默认并标注待确认 | `MIT` |
| ④ | 详尽度 | 否 | 默认「取证到什么写什么，篇幅不设上限」；想更展开就说「写详细」 | `写详细` |

交互过程大致是这样：

```
你：用 homepage-doc-writer 写个文档
AI：请填这几项（✅必填，○可跳过）：
    ① 项目 id    ✅  如 demo
    ② 源码位置   ✅  如 E:/projects/demo
    ③ 开源协议   ○  如 MIT / MIT-2
    ④ 详尽度     ○  默认已详尽，想展开可写「写详细」
    可以一次填完（demo / E:/projects/demo / MIT / 写详细），也可以一项一项来。
你：demo / E:/projects/demo / MIT / 写详细
AI：（判定模式 → 取证 → 生成 → 接入站点 → 校验构建 → 交付清单）
```

**两个特例**：

- 你只给了项目名、没给源码位置，但本地工作区能**唯一定位**到同名目录 → AI 会先与你确认，确认后再继续。
- 判定有歧义（目标目录部分存在、话术里同时含「新增」和「升级」）→ AI 会先问你确认，不擅自选一条路。

---

## 4. AI 拿到请求后做什么：三种模式

AI 动手前会先读 `theme/data/projects.js` 和目标目录 `docs/projects/<id>/`，判定模式并把结果告诉你。

| 模式 | 判定条件 | 走哪段流程 |
| --- | --- | --- |
| **A 新建** | `projects.js` 无此 id，或 `docs/projects/<id>/` 不存在 | 新建流程第 1–6 步（见第 5 节） |
| **B 结构升级** | 项目已存在，但文档是老结构：有 `index/client/server/deps` 等顶层子页，缺 `guide/reference/deploy/dev` 四类目录 | 升级分支 B（见第 6 节） |
| **C 增量更新** | 项目已存在，且四类目录齐备（navpanel、已迁移过的 qsm 等） | 升级分支 C（见第 6 节） |

---

## 5. 模式 A：新建流程（六步）

### 第 1 步 · 读约定与样板

读仓库根 `文档写作约定.md`、读 `theme/data/projects.js` 确认字段格式、读 navpanel 样板四篇（`index.md`、`README.md`、`guide/01-getting-started.md`、`reference/01-api.md`）。

### 第 2 步 · 分析源码，填事实表

把 `assets/facts-sheet.md` 复制到**工作记忆**填写（**不要**复制进 `docs/`）。从源码逐项取证：身份、版本号、构建单元、配置、行为、边界与安全、部署运维、开发维护、依赖。

几个硬约定：

- **版本号真源**：逐字取自源码清单文件的顶层 `version`，不沿用旧文档的值。
  - Android 读 `gradle.properties` 的 `QSC_VERSION_NAME`（构建真源优先）；
  - 有 `package.json` 读其**顶层** `version`（嵌套的 `devEngines.packageManager.version` 是工具约束，不是产品版本）；
  - Rust 读 `Cargo.toml` 的 `[package] version`。
  - 多构建单元各有版本时（如 qsm 客户端 1.1.5 / 服务端 `SERVER_VERSION` 1.1.6）分别写清。
- **禁止用常识补空**：取不到的写「待确认」，并在最终交付说明里列出。
- 采集量决定详细度——「取证到什么写什么，篇幅不设上限；数量提示只是下限」，不得以「对齐样板篇幅」「内容重复」「表达简洁」为由删减已取证事实。

### 第 3 步 · 生成文章

所有专题文章先按四类归位，每类至少一篇；事实表覆盖更多主题就加篇目，文件名 `NN-短英文.md`，类内从 `01` 连续编号。

| 类别 | 目录 | 回答什么 | 标准主题 |
| --- | --- | --- | --- |
| 使用指南 | `guide/` | 怎么用起来、用顺手 | 安装启动 / 账号 / 日常操作 / 设置 / 共享 |
| 参考手册 | `reference/` | 查参数、接口、字段、限制 | API / 配置 / 数据模型 / 脚本 / 安全 / 限制与错误 |
| 部署运维 | `deploy/` | 怎么装、配、升级回滚 | Docker / systemd / 反代 HTTPS / 备份回滚 |
| 开发维护 | `dev/` | 代码结构、构建、测试、排障 | 架构 / 构建 / 测试 CI / 故障排查 |

两个可选扩展：

- **`components/`（第五类，仅组件库项目）**：每个组件有独立 API/示例时放这里，`SUBDIR_LABELS` 加 `components: '组件'`，README 与 index 加分类入口。默认写静态参考（Props/Events/Slots、类型、可复制示例），动态预览与真机扫码留上游文档站并用外链指引。
- **多应用项目**：每个维护中的应用在 `guide/` 下单独成篇，共性配置留 `reference/`，总览留 `dev/01-architecture.md`；`subprojects` 仍一律 `[]`。

某类确实不适用时先向你确认，不得静默省略。

### 第 4 步 · 接入站点（关键，不能省）

1. 在 `theme/data/projects.js` 的 `projects` 数组追加条目，字段照抄相邻结构（含 `id/name/fullName/desc/tags/accent/icon/github/download/website/version/detailTitle/tagline/subprojects/iconBg/platform/type/lang`）。
2. 左树/右目录由 `config.mjs` 构建期扫描自动生成，**新文章无需登记** `subprojects`；四类结构一律 `subprojects: []`。
3. `index.md` 文档导航写六行（文档中心 + 四类首篇 + 开源协议）；`README.md` 用五类分类表汇总全部文章与协议页。
4. `config.mjs` 的 `SUBDIR_LABELS` 必须含 `license: '开源协议'`。
5. 图标缺失时生成 `docs/public/icons/<id>.svg`：站点风格 `viewBox="0 0 64 64"`、`stroke="#22d3ee"`、`stroke-width="3"`、圆角端点。
6. 首页筛选靠 `theme/data/ui-state.js` 的 `matchType()` 匹配 `type`（`桌面` / `Web` / `移动` / `工具|命令行|Library`），不匹配时项目只在「全部」出现。
7. `theme/data/site.js` 的 `homeCategories` / `navCategories` 可选归类；要显示开源芯片与左树协议分组，在 `projects.js` 条目加 `openSource: { license, notice }`。
8. 不删除仍登记在 `projects.js` 里的旧页面。
9. **新增项目使首页图标数 +1，必须确认散点坐标能容纳**：`HomeContent.vue` 的图标坐标须由 `scatterPoints` 动态分配，不得 `scatter[i % scatter.length]` 取模复用或裸 `scatter[i]`。这是接入新项目必需的连带修复，不算迁就文章。

### 第 5 步 · 校验

```bash
python .workbuddy/skills/homepage-doc-writer/scripts/validate_docs.py <id>
npm run docs:build
```

任何 `[FAIL]` 都要修完再交付。详见第 8 节。

### 第 6 步 · 交付说明

AI 会列出：新增/修改文件清单、`projects.js` 登记变更、校验与构建结果、待确认项。**不会只回一句「已完成」**——如果它这么回，你可以要求补全。

---

## 6. 模式 B / C：升级已有文档

两种升级都先定范围再动手。话术里已交代的决策点不再重复问。

### 6.1 模式 B：老结构 → 四类结构

**这是页面增删级改动，动手前必须确认三项**：

| 决策点 | 选项 | 默认 |
| --- | --- | --- |
| 旧页处置 | 备份后删除 / 原地保留 / 覆盖 | 备份后删除 |
| 源码范围 | 多源码合并为一个文档包 / 拆成多个独立项目 | 合并为一个包 |
| 旧页归属 | 备份目录放仓库根 `_archive/` | `_archive/<id>-docs-legacy/` |

执行顺序：

1. **备份**：用 `git mv` 把旧页移到 `_archive/<id>-docs-legacy/`（必须在 `docs/` 外，否则会被 VitePress 发布）。git 记为 rename，保留历史。
2. **重新取证**：复用旧页已核实内容，同时按新建第 2 步从源码复核；版本、端口、API、依赖以源码为真源，取不到写「待确认」。内容重组自旧页，不凭空编造。
3. **生成四类文档包**：`index.md` / `deps.md` / `README.md` + 四类文章，写法照样板。
4. **更新 `projects.js`**：顶层子页已删则 `subprojects: []`；其余字段只在取证发现变化时改。图标沿用，缺失才生成。
5. **清残留**：`config.mjs` 设了 `emptyOutDir: false`，删掉的旧页产物仍留在 dist。删除整个 `docs/.vitepress/dist` 再重建，确认无 `client.html` / `server.html` 等旧产物与旧 chunk。
6. **校验交付**：跑不带 `--legacy` 的校验 + 构建，列改动清单与待确认项。

话术示例：

> 按本项目规范，把 `demo` 文档升级到四类结构，源码在 `E:/projects/demo`。旧页先备份到 `_archive/`，多个源码合并为一个文档包。

### 6.2 模式 C：四类结构增量更新

**不删页、不改结构**，只定范围：

| 决策点 | 选项 | 默认 |
| --- | --- | --- |
| 更新范围 | 全量重扫 / 只改变化篇目 | 只改变化篇目 |
| 变化依据 | 用户指定 / 从源码 diff 推断 | 从源码取证后列出变化点给你确认 |

执行顺序：读现状 → 重新取证列差异请你确认 → 定点改写（沿用 frontmatter 与 `##` 主链骨架）→ 变化涉及全局事实时连带更新 `index.md` / `deps.md` / `README.md` / `projects.js` 的 `version` → 校验交付（**不删 dist**，无删页无需清残留）。

话术示例：

> 按本项目规范，根据最新源码刷新 `demo` 文档，源码在 `E:/projects/demo`。只改 HTTP 接口相关文章，其余不动。

---

## 7. 开源协议专项

协议是跨文件的全局事实，这里单独讲清楚。

### 7.1 两种话术，两种动作

| 话术 | 含义 | 动作 |
| --- | --- | --- |
| 「**添加**协议 X」 | 新建项目时协议取 X | 按 X 生成 `LICENSE` 全文与协议声明页，无需等源码取证 |
| 「**更改**协议为 X」 | 对已有项目做协议变更 | 走下方五处联动清单 |

协议名**照你原文写入** `openSource.license`（含 `MIT-2` 这类自定义名），不擅自规范化成标准 SPDX 名。

### 7.2 协议来源优先级（指令最高）

1. **调用指令显式给出的协议名**（最高，源码不得覆盖）
2. 目标项目仓库根目录 `LICENSE`
3. 仓库 README 的 License 段
4. `package.json` 的 `license` 字段
5. `Cargo.toml` 的 `license`
6. 都没有 → MIT 默认，并在交付说明标注待确认

协议全文：标准协议（MIT / Apache-2.0 / GPL-3.0 等）用对应权威全文；`MIT-2` 等自定义名若源码与目标仓库都取不到全文，**放占位说明并标注待补，不得编造法律条文**。

### 7.3 「更改协议」五处联动清单（漏一处即未完成）

| # | 位置 | 改成什么 |
| --- | --- | --- |
| 1 | `theme/data/projects.js` 该项目 `openSource.license` | 改为 X；`notice` 不动 |
| 2 | `license/LICENSE` | 换成 X 的协议全文（取不到放占位并标注待补） |
| 3 | `license/PROJECT_NOTICE.md` | 「介绍」的协议项、「核心特性」的许可类型、`## 使用与分发` 表格及说明里的协议名全改为 X；「协议原文」外链改指向 X 官方页；首行返回链接与 `<<< @/projects/<id>/license/LICENSE` 导入行保持不变 |
| 4 | `index.md` / `deps.md` / `README.md` 正文 | 提到旧协议名则同步替换，未提到不动 |
| 5 | 构建产物 | 无删页，**不删 dist**，`npm run docs:build` 覆盖更新即可 |

若该项目原本没有 `openSource` 字段（首次添加协议），按新建第 3 步建 `license/` 两文件 + 第 4 步接入，不套「替换」而是「新增」。

### 7.4 显示条件与链接闭环

- `projects.js` 项目条目**有 `openSource` 字段**才：Hero 显示状态灯芯片、左树显示「开源协议」分组、校验器要求 `license/` 目录。三者条件一致。
- 芯片上的协议名链接由组件自动拼成 `/projects/<id>/license/PROJECT_NOTICE.html`，**跳站内声明页**（不跳外链，也没有 `licenseUrl` 配置项）。
- 协议原文外链写在 `license/PROJECT_NOTICE.md` 的「协议原文」章节，作为页内链接。
- 声明页用代码片段 `<<< @/projects/<id>/license/LICENSE`（`@` 指向 docs 根目录，**不带** `docs` 前缀）渲染全文——`LICENSE` 是唯一数据源，改协议只改这一处。

---

## 8. 产出清单与站点机制

### 8.1 完整产出（以 `demo` 为例）

```
docs/projects/demo/
├── index.md                      # 总览页（DocLayout，必须有）
├── deps.md                       # 第三方依赖页（必须有）
├── README.md                     # 文档中心：五类总索引 + 阅读路径
├── guide/NN-slug.md              # 使用指南（至少一篇）
├── reference/NN-slug.md          # 参考手册（至少一篇）
├── deploy/NN-slug.md             # 部署运维（至少一篇）
├── dev/NN-slug.md                # 开发维护（至少一篇）
└── license/                      # 开源协议（有 openSource 时必需，固定两文件，不参与 NN 编号）
    ├── LICENSE                   #   许可全文，默认 MIT（源码有则逐字复制）
    └── PROJECT_NOTICE.md         #   开源协议与声明页（DocLayout，代码片段渲染协议全文）
docs/public/icons/demo.svg        # 项目图标，缺失时按站点风格生成
theme/data/projects.js            # 追加条目；加 openSource 才显示芯片与协议分组
theme/data/site.js                # 可选：首页/顶栏归类
docs/.vitepress/config.mjs        # SUBDIR_LABELS 需含 license: '开源协议'
```

**关键**：四类文章、协议声明页和文档中心都用 `layout: DocLayout` + `sidebar: false` + `parent`，正文首行 `[← 返回 …]`，首标题 `##`——不是默认布局、不是 `#` 开头。`LICENSE` 是纯文本例外，不套 DocLayout。

### 8.2 站点机制速记（写作前必读）

这些是本项目特有的坑，通用写作套路不适用：

| 机制 | 规则 |
| --- | --- |
| `cleanUrls: false` | 跨页链接必须写真实 `.html` 路径，如 `/projects/demo/guide/01-getting-started.html` |
| `ignoreDeadLinks: true` | 构建不会报死链，必须靠校验脚本自检 |
| 侧边栏 / 文档树 | 侧栏来自 `projects.js` 的 `subprojects` + 固定 `deps.html`；左树/右目录由 `config.mjs` 构建期扫描自动生成，新文章无需登记，分组默认折叠 |
| `layout: DocLayout` | 总览、依赖、文档中心、四类文章都用；Hero 已渲染 h1，正文首标题只能是 `##`，右目录只收 `h2` |
| `parent:` frontmatter | 没有组件读取，但样板统一写在四类文章与 README 上作为归属标记；返回链接靠正文首行 `[← 返回]` |
| 提示块 | 项目色变体仅 `.tip-<id>`（qsm/launcher/qsplayer/qsc/rbump/uikit）；其他项目用 `::: tip`；`<Tip>` 组件未注册，**一律禁用** |
| 文档目录 | `docs/` 下任何备份目录/草稿都会被发布成页面，不要留在里面 |

---

## 9. 校验与构建

生成后必须跑这两条，任何 `[FAIL]` 都要修完再交付：

```bash
# 校验（登记、必需文件、frontmatter、图标、四类目录+license、README 覆盖率、
#       站内链接、占位符、版本一致性、文章编号连续、dist 一致性、Vue 解析风险、
#       详尽度下限、首页图标散点）
python .workbuddy/skills/homepage-doc-writer/scripts/validate_docs.py demo

# 生产构建
npm run docs:build
```

退出码：`0` 通过，`1` 存在失败，`2` 仓库根定位失败。

校验四类结构尚未建立的旧项目加 `--legacy` 跳过分类检查：

```bash
python .workbuddy/skills/homepage-doc-writer/scripts/validate_docs.py qsm --legacy
```

改动校验脚本后必须跑回归测试（临时仓库注入 14 类用例，不碰正式文档，最终 21/21 通过）：

```bash
python .workbuddy/skills/homepage-doc-writer/scripts/test_validate_docs.py
```

---

## 10. 常见问题与避坑

| 现象 | 原因 / 处理 |
| --- | --- |
| 页面能打开但左侧导航不到 | 只写了文章、**没登记 `projects.js`**——视为未完成，必须补登记 |
| 同一篇文章在左树出现两次 | 四类结构项目还留着 `subprojects` 登记，清空为 `[]` |
| 老页删了线上还能访问 | `emptyOutDir: false` 留下 dist 残留，删整个 `docs/.vitepress/dist` 再重建 |
| 构建通过但有死链 | `ignoreDeadLinks: true` 不报死链，跑校验脚本自检 |
| 首页图标重叠 / SSR 报 `Cannot read properties of undefined` | `HomeContent.vue` 用取模坐标或裸 `scatter[i]`，改成 `scatterPoints` 动态分配 |
| 协议声明页里看不到 LICENSE 全文 | 缺 `<<< @/projects/<id>/license/LICENSE` 导入行，或 `@` 写成了 `@/docs/...` |
| Hero 没显示开源芯片 / 左树没协议分组 | `projects.js` 该项目条目没有 `openSource` 字段 |
| 文档目录里多了备份文件夹 | `docs/` 下的备份会被发布，移到仓库根 `_archive/` |
| `<Tip>` 写法在构建后异常 | 该组件未注册，一律改用 `::: tip` 或 `.tip-<id>` |

---

## 11. 维护约定（改 skill 时看这里）

| 想改什么 | 改哪个文件 |
| --- | --- |
| 写作规范（frontmatter、排版、链接、详尽度、版本号真源） | 仓库根 `文档写作约定.md`（第 4.0 节详尽度总纲、第 6.1 节版本号真源）——**唯一权威** |
| 执行顺序、产出清单、接入步骤 | `SKILL.md` |
| 四类主题菜单、`license/` 规则 | `references/category-map.md` |
| 源码取证点 | `assets/facts-sheet.md`（采集量直接决定详细度） |
| 校验项 | `scripts/validate_docs.py`，改完跑 `test_validate_docs.py`（21/21 通过）并用现有项目复验 |
| 面向人的说明 | `README.md`（速查）+ 本文件 `USAGE.md`（教程） |

两条底线：

- 详尽度细则只在 `文档写作约定.md` 第 4.0 节维护，本目录各处只留一句底线 + 指向，**不要复制细则**。
- 改 `SKILL.md` 的 `description` 时保持中位、无尖括号（skill 校验器要求），可用 skill-creator 的 `quick_validate.py` 复验结构。

改完按项目约定提交即可——**只 commit，不 push**。
