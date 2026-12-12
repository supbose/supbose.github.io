# homepage-doc-writer 使用说明

本目录是 homepage 仓库（VitePress 项目主页与文档站）的**项目级 skill**：给一个项目 id 和源码位置，AI 就能产出可直接发布的文档包，并把它接入站点导航。

- **SKILL.md**：AI 执行用的流程与规则（机器可读，带 frontmatter）。
- **本文件**：给人看的用法说明、命令速查、目录职责、维护方式。
- **仓库根目录 `文档写作约定.md`**：写作规范的唯一权威来源；与 SKILL.md 冲突时以它为准。
- **权威样板 `docs/projects/navpanel/`**：所有页面的 frontmatter、骨架、链接写法都照它来；规范与样板冲突时改规范。

---

## 1. 一句话用法

在 WorkBuddy 对话里这样说即可触发：

> 按本项目规范，为 `demo` 生成项目文档，源码在 `E:/projects/demo`。

skill 会完成：分析源码 → 生成文档 → 登记站点数据 → 生成图标 → 构建校验 → 交付清单。两个输入是硬要求：

| 输入 | 是否必需 | 说明 |
| --- | --- | --- |
| 项目 id | 是 | 小写英文短名，如 `demo`，决定 `docs/projects/<id>/` 与路由 |
| 源码位置 | 是 | 本地路径 / 仓库地址 / 素材。缺失时 AI 会先问，不凭项目名编内容 |

若只给了项目名、本地又能唯一定位到同名目录，AI 会先与你确认再继续。

### 让文档写得更详细（默认已详尽）

本 skill 默认按「**取证到什么写什么，篇幅不设上限；数量提示只是下限**」执行，用户要求详细时主动展开原理、调用链、数据流转和失败场景，可加篇目不再确认。完整规则（事实利用率、深度维度等）见根目录 `文档写作约定.md` 第 4.0 节——**这是唯一权威，本目录其他文件不复制细则**。想再强调时，在话术里加一句即可：

> 按本项目规范，为 `demo` 生成项目文档，源码在 `E:/projects/demo`。写详细些：配置项列全并标出处，接口给请求响应样例，故障排查写清检查命令，素材多的主题单独成篇。

### 升级已有文档

同一套 skill 也负责升级已存在的项目文档。你只要在话术里说清「升级 / 刷新 / 迁移」，并给出**项目 id + 源码位置**，AI 会先读 `projects.js` 与目标目录判定属于哪种模式，再按对应分支执行；有歧义时先跟你确认，不擅自覆盖。

**模式判定（AI 自动完成）**

| 模式 | 判定条件 | 路径 |
| --- | --- | --- |
| A 新建 | `projects.js` 无此 id，或文档目录不存在 | 新建流程第 1–6 步 |
| B 结构升级 | 有 `index/client/server/deps` 等顶层子页，缺四类目录 | 备份 → 重组内容 → 清空 `subprojects` → 清 dist 残留 |
| C 增量更新 | 四类目录齐备（navpanel、已迁移的 qsm 等） | 重新取证 → 列差异 → 定点改写 → 同步关联页 |

**可直接复制的话术**

老结构升级到四类：

> 按本项目规范，把 `demo` 文档升级到四类结构，源码在 `E:/projects/demo`。旧页先备份到 `_archive/`，多个源码合并为一个文档包。

四类结构增量更新：

> 按本项目规范，根据最新源码刷新 `demo` 文档，源码在 `E:/projects/demo`。只改 HTTP 接口相关文章，其余不动。

**AI 会自动做的事**

| 步骤 | 动作 |
| --- | --- |
| 1 探查 | 读约定、样板、`projects.js`，判定当前是老结构还是四类结构 |
| 2 取证 | 重新读源码，版本 / 端口 / API / 依赖以源码为真源，取不到的写「待确认」 |
| 3 生成 | 按模式重组或定点改写，内容复用旧页、不凭空编造 |
| 4 接入 | 模式 B 清空 `subprojects`；模式 C 通常不动接入数据 |
| 5 校验 | 跑校验脚本 + 生产构建，修完所有 `[FAIL]` |
| 6 交付 | 列改动清单与待确认项 |

**升级后校验**：命令同第 4 节（不带 `--legacy`；只有模式 B 迁移前的旧页才用 `--legacy`）。

**两个必记的坑**

- 模式 B 涉及删页：先 `git mv` 备份到 `_archive/<id>-docs-legacy/`（必须在 `docs/` 外，否则会被发布成页面），保留 git 历史。
- `emptyOutDir: false`：删掉的旧页其产物仍残留在 dist，线上仍可访问。模式 B 升级后删整个 `docs/.vitepress/dist` 再重建（dist 不进 git，安全）；模式 C 不删页，无需清。

完整规则见 `SKILL.md` 的「模式判定」「升级分支 B / C」两节。

---

## 2. 会产出什么

以 `demo` 为例，一个完整文档包包含：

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
    └── PROJECT_NOTICE.md         #   开源协议与声明页（DocLayout，用 <<< @/projects/<id>/license/LICENSE 渲染协议全文）
docs/public/icons/demo.svg        # 项目图标，缺失时按站点风格生成
theme/data/projects.js            # 追加 demo 条目；加 openSource: { license, notice } 才显示开源芯片与左树协议分组
theme/data/site.js                # 可选：首页/顶栏归类
docs/.vitepress/config.mjs        # SUBDIR_LABELS 需含 license: '开源协议'
```

四类文档缺一不可；某类确实不适用时要先确认，不能静默省略。文件名 `NN-短英文.md`，类内从 `01` 连续编号。各类写什么见 `references/category-map.md`（表中主题是最低集合，事实表覆盖更多就加文章）。`license/` 是必需的第五类，但固定为 `LICENSE` + `PROJECT_NOTICE.md` 两个文件、不走编号；协议信息来源优先级：目标仓库 `LICENSE` > README License 段 > `package.json`/`Cargo.toml` 的 license 字段 > MIT 默认（标注待确认）。**四类结构的项目一律 `subprojects: []`**（样板 navpanel 与 launcher/qsm/qsc 等均已清空）：文章已被构建期扫描收进四类分组，若再登记到 `subprojects`，左树会把同一篇显示两次。模式 B 升级时清空它是硬性步骤，不是可选项。**篇数和篇幅都不设上限，详细度由源码取证结果决定（口径见 `文档写作约定.md` 第 4.0 节）。**

**关键提醒**：四类文章、协议声明页和文档中心也用 `layout: DocLayout` + `sidebar: false`+ `parent`，正文首行 `[← 返回 …]`，首标题 `##`——不是默认布局、不是 `#` 开头。`LICENSE` 是纯文本例外，不套 DocLayout。

> 注意：只写文章、不登记 `projects.js` 视为**未完成**——页面存在但导航不到。

---

## 3. 站点机制速记（写作前必读）

这些是本项目特有的坑，通用写作套路不适用：

| 机制 | 规则 |
| --- | --- |
| `cleanUrls: false` | 跨页链接必须写真实 `.html` 路径，如 `/projects/demo/guide/01-getting-started.html` |
| `ignoreDeadLinks: true` | 构建不会报死链，必须靠校验脚本自检 |
| 侧边栏 / 文档树 | 侧栏来自 `projects.js` 的 `subprojects` + 固定 `deps.html`；左树/右目录由 `config.mjs` 构建期扫描 `docs/projects/<id>/` 自动生成，新文章无需登记，分组默认折叠 |
| `layout: DocLayout` | 总览、依赖、文档中心、**四类文章**都用；Hero 已渲染 h1，正文首标题只能是 `##`，右目录只收 `h2` |
| `parent:` frontmatter | 没有组件读取，但样板统一写在四类文章与 README 上，作为归属标记；返回链接靠正文首行 `[← 返回]` |
| 提示块 | 项目色变体仅 `.tip-<id>`（qsm/launcher/qsplayer/qsc/rbump/uikit）；其他项目用 `::: tip`；`<Tip>` 组件未注册，**一律禁用**（校验器对全部 md 含 deps.md / index.md 扫描） |
| 文档目录 | `docs/` 下的任何备份目录/草稿都会被发布成页面，不要留在里面 |

---

## 4. 校验与构建

生成后必须跑这两条，任何 `[FAIL]` 都要修完再交付：

```bash
# 校验新项目（登记、必需文件、总览/依赖/四类文章与协议页 frontmatter、图标、
# 四类目录 + license/、README 文档中心、站内链接、占位符、构建产物）
python .workbuddy/skills/homepage-doc-writer/scripts/validate_docs.py demo

# 生产构建
npm run docs:build
```

改动校验脚本后必须跑回归测试——它在临时仓库里注入 14 类用例（版本不一致、README 漏链、编号跳号、dist 残留、裸尖括号、大写占位符、骨架文、deps 内 Tip、注释/v-pre/冒号表格放行、首页图标取模复用坐标及其放行等），断言缺陷被抓到、合法写法不误报，不碰正式文档：

```bash
python .workbuddy/skills/homepage-doc-writer/scripts/test_validate_docs.py
```

校验脚本退出码：通过 `0`，存在失败 `1`，仓库根定位失败 `2`。校验四类结构尚未建立的旧项目时加 `--legacy` 跳过分类检查：

```bash
python .workbuddy/skills/homepage-doc-writer/scripts/validate_docs.py qsm --legacy
```

---

## 5. 目录结构

```
.workbuddy/skills/homepage-doc-writer/
├── SKILL.md                     # AI 执行流程（入口，含 frontmatter）
├── README.md                    # 本文件：使用说明
├── assets/
│   ├── overview.md.tpl          # 总览页模板（六行导航 + 部署速览 + FAQ）
│   ├── deps.md.tpl              # 依赖页模板（库/版本/协议/用途 四列）
│   ├── readme.md.tpl            # 文档中心模板（五类分类表 + 阅读路径）
│   ├── topic.md.tpl             # 四类文章模板（DocLayout + 主链骨架）
│   ├── LICENSE.tpl              # MIT 许可全文模板（默认协议兜底）
│   ├── PROJECT_NOTICE.md.tpl    # 开源协议与声明页模板（DocLayout）
│   └── facts-sheet.md           # 源码事实采集表
├── references/
│   └── category-map.md          # 四类专题 + 开源协议的主题菜单与写作重点
├── scripts/
│   ├── validate_docs.py         # 文档包校验脚本
│   └── test_validate_docs.py    # 校验器回归测试（故障注入，临时仓库）
```

模板中的 `{{...}}` 是占位符，产出时必须全部替换；校验脚本会检查残留。采集事实时把 `facts-sheet.md` 复制到工作记忆填写，**不要**复制进 `docs/`。

---

## 6. 维护约定

- 改写作规范（frontmatter、排版、链接规则、详尽度、版本号真源）→ 改根目录 `文档写作约定.md`（第 4.0 节详尽度总纲、第 6.1 节版本号真源）。详尽度细则只在第 4.0 节维护；本目录各处只留一句底线 + 指向，不要复制细则。**版本号必须逐字取自源码清单的顶层 version**：Android 读 gradle.properties 的 `QSC_VERSION_NAME`（构建真源优先），其余有 package.json 读其顶层 `version`，Rust 读 Cargo.toml；嵌套的 `devEngines.packageManager.version` 等工具约束不算产品版本。
- 改执行顺序、产出清单、接入步骤 → 改 `SKILL.md`（「详尽度硬要求」在开头）。
- 改四类主题菜单与 license/ 协议目录规则 → 改 `references/category-map.md`。
- 改源码取证点 → 改 `assets/facts-sheet.md`（采集量直接决定文档详细度）。
- 新增/调整校验项 → 改 `scripts/validate_docs.py`，跑 `scripts/test_validate_docs.py`（故障注入回归，14/14 通过）并用现有项目复验。
- 本目录已纳入 git 跟踪；`.cnb.yml` 的 GitHub 同步 `exclude` 含 `.workbuddy/`，因此这些内部文件不会外发到公开站点仓库。

献策或修正时保持 SKILL.md 的描述字段中位、无尖括号（skill 校验器要求），改完可用 skill-creator 的 `quick_validate.py` 复验结构。
