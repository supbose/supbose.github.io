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

---

## 2. 会产出什么

以 `demo` 为例，一个完整文档包包含：

```
docs/projects/demo/
├── index.md                      # 总览页（DocLayout，必须有）
├── deps.md                       # 第三方依赖页（必须有）
├── README.md                     # 文档中心：四类总索引 + 阅读路径
├── guide/NN-slug.md              # 使用指南（至少一篇）
├── reference/NN-slug.md          # 参考手册（至少一篇）
├── deploy/NN-slug.md             # 部署运维（至少一篇）
└── dev/NN-slug.md                # 开发维护（至少一篇）
docs/public/icons/demo.svg        # 项目图标，缺失时按站点风格生成
theme/data/projects.js            # 追加 demo 条目；无顶层子页时 subprojects: []
theme/data/site.js                # 可选：首页/顶栏归类
```

四类文档缺一不可；某类确实不适用时要先确认，不能静默省略。文件名 `NN-短英文.md`，类内从 `01` 连续编号。各类写什么见 `references/category-map.md`。样板 navpanel 没有顶层子项目页，新项目照此办理。

**关键提醒**：四类文章和文档中心也用 `layout: DocLayout` + `sidebar: false`+ `parent`，正文首行 `[← 返回 …]`，首标题 `##`——不是默认布局、不是 `#` 开头。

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
| 提示块 | 项目色变体仅 `.tip-<id>`（qsm/launcher/qsplayer/qsc/rbump/uikit）；其他项目用 `::: tip`；`<Tip>` 组件未注册，不要模仿 navpanel 总览页那处历史遗留 |
| 文档目录 | `docs/` 下的任何备份目录/草稿都会被发布成页面，不要留在里面 |

---

## 4. 校验与构建

生成后必须跑这两条，任何 `[FAIL]` 都要修完再交付：

```bash
# 校验新项目（登记、必需文件、总览/依赖/四类文章 frontmatter、图标、
# 四类目录、README 文档中心、站内链接、占位符、构建产物）
python .workbuddy/skills/homepage-doc-writer/scripts/validate_docs.py demo

# 生产构建
npm run docs:build
```

校验脚本退出码：通过 `0`，存在失败 `1`，参数错误 `2`。校验四类结构尚未建立的旧项目时加 `--legacy` 跳过分类检查：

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
│   ├── overview.md.tpl          # 总览页模板（五行导航 + 部署速览 + FAQ）
│   ├── deps.md.tpl              # 依赖页模板（库/版本/协议/用途 四列）
│   ├── readme.md.tpl            # 文档中心模板（四类分类表 + 阅读路径）
│   ├── topic.md.tpl             # 四类文章模板（DocLayout + 主链骨架）
│   ├── subproject.md.tpl        # 顶层子项目页模板（仅老项目用，新项目不用）
│   └── facts-sheet.md           # 源码事实采集表
├── references/
│   └── category-map.md          # 四类文档的主题菜单与写作重点
└── scripts/
    └── validate_docs.py         # 文档包校验脚本
```

模板中的 `{{...}}` 是占位符，产出时必须全部替换；校验脚本会检查残留。采集事实时把 `facts-sheet.md` 复制到工作记忆填写，**不要**复制进 `docs/`。

---

## 6. 维护约定

- 改写作规范（frontmatter、排版、链接规则）→ 改根目录 `文档写作约定.md`。
- 改执行顺序、产出清单、接入步骤 → 改 `SKILL.md`。
- 改四类主题菜单 → 改 `references/category-map.md`。
- 新增/调整校验项 → 改 `scripts/validate_docs.py`，并用现有项目回归测试。
- 本目录已纳入 git 跟踪；`.cnb.yml` 的 GitHub 同步 `exclude` 含 `.workbuddy/`，因此这些内部文件不会外发到公开站点仓库。

献策或修正时保持 SKILL.md 的描述字段中位、无尖括号（skill 校验器要求），改完可用 skill-creator 的 `quick_validate.py` 复验结构。
