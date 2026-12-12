# navpanel 增量更新预演报告

> 性质：`homepage-doc-writer` skill **模式 C（增量更新）**的一次完整预演。
> 范围：只读探查 + 差异核查，**未读取源码仓库、未生成或修改任何项目文档、未构建**。
> 日期：2026-12-13　｜　对象：`navpanel`　｜　结果：**0 失败 / 0 警告，无差异**。

这份报告演示的是 skill 在「源码不可得」时如何处理增量更新：诚实取证、列差异、差异为空就停，绝不为了让演示「有内容」而编造改动。

---

## 1. 触发话术

> 按本项目规范，根据最新源码刷新 `navpanel` 文档。

模式 C 的输入契约只需 **项目 id**（`navpanel`）+ **源码位置**。本次预演没有本地源码副本，因此源码相关取证项按 skill 规则标记为「待确认」，只用可读到的真源（登记数据、文档自身、校验脚本）做核查。

---

## 2. 模式判定（读现状）

| 检查项 | 真实结果 | 结论 |
| --- | --- | --- |
| `theme/data/projects.js` 已登记 id | 在 9 个登记项目内（qsm / launcher / qsplayer / navpanel / innokit / qsc / rbump / uikit / qswui） | 已存在，非模式 A 新建 |
| 四类目录齐备 | `guide/`(9) `reference/`(6) `deploy/`(4) `dev/`(4) + `license/`(LICENSE + PROJECT_NOTICE.md) | 结构完整，非模式 B 老结构 |
| `subprojects` | `[]` | 已归位，无重复登记 |
| `openSource` + 协议闭环 | `openSource: { license: 'MIT', notice: '仅供开发学习使用' }`，声明页含 `<<< @/projects/navpanel/license/LICENSE` | 协议闭环完整 |

**判定：模式 C 增量更新** —— 不删页、不改结构、不清 dist。

现存文件树（27 篇 md，其中专题文章 23 篇）：

```
docs/projects/navpanel/
├── index.md  deps.md  README.md
├── guide/      01-getting-started.md … 09-database-console.md      (9 篇)
├── reference/  01-api.md … 06-limits-and-errors.md                 (6 篇)
├── deploy/     01-docker.md … 04-upgrade-backup-rollback.md        (4 篇)
├── dev/        01-architecture.md … 04-troubleshooting.md          (4 篇)
└── license/    LICENSE  PROJECT_NOTICE.md
```

---

## 3. 重新取证（可用真源）

| 取证项 | 来源 | 结果 |
| --- | --- | --- |
| 项目身份 / 技术栈 | `projects.js` + `index.md` frontmatter | NavPanel，Python FastAPI + TypeScript，Web 应用 / Linux 自建 |
| 版本真源 | `projects.js` `version` vs `index.md` frontmatter `version` | 两者均 `v3.1.13` ✅ 一致 |
| 源码仓库 | `projects.js` `github` | `https://cnb.cool/supbose/python/siteWeb` |
| 本地源码副本 | 常见路径探查（`/e/projects/*`、`/e/*siteWeb*` 等） | **未找到** → 涉及源码的取证项一律标「待确认」，不凭空编造 |

> skill 的硬规则：取不到就写「待确认」并在交付说明里列出，禁止用常识补空。本次预演严格遵守——没有源码，就不产生任何「推测出来的差异」。

---

## 4. 只读校验结果

执行命令（不修改任何文件）：

```bash
python .workbuddy/skills/homepage-doc-writer/scripts/validate_docs.py navpanel
```

结果：**0 失败，0 警告**（退出码 0）。关键检查项：

| 检查项 | 结果 |
| --- | --- |
| 首页图标坐标为 `scatterPoints` 动态分配 | ✅ |
| `projects.js` 登记 + 图标 `/icons/navpanel.svg` | ✅ |
| 站内 `.html` 链接全部有效 | ✅（逐条 PASS） |
| 四类文章详尽度结构下限 | ✅ |
| `license/PROJECT_NOTICE.md` 合规 DocLayout + 协议全文导入 | ✅ |
| README 覆盖全部 23 篇专题文章 | ✅ |
| 四类文章编号连续：guide 01..09 / reference 01..06 / deploy 01..04 / dev 01..04 | ✅ |
| 版本号一致 `v3.1.13` | ✅ |
| dist 产物与源码一一对应（27 篇），无旧产物残留 | ✅ |

---

## 5. 差异清单

> **未发现任何需要改动的差异。**

- 无新版源码可供对照 → 无「源码变化导致」的差异
- 文档自身结构、编号、链接、版本、协议、构建产物全部自洽 → 无「自洽性修复」差异

**按模式 C 流程，下一步本该是「列出变化点请你确认要改哪些」**。本次差异为空，因此真实执行到这里就会停止：

| 关联页 | 是否需要动 |
| --- | --- |
| `index.md`（部署速览 / 版本） | 不动 |
| `deps.md`（版本 / 协议） | 不动 |
| `README.md`（文章清单） | 不动 |
| `projects.js` 的 `version` | 不动 |
| `dist` | **不删**（模式 C 无删页，且产物一致） |

也无需重跑 `npm run docs:build`——没有改动可同步。

---

## 6. 预演结论

这次预演完整演示了 skill 在模式 C 下的判断链：

```
读现状 → 判定模式 C → 重新取证（真源一致 / 源码缺失标待确认）
       → 只读校验（0 失败）→ 列差异（空）→ 停在「请你确认」这一步
```

**价值点**：skill 不会为了「显得有产出」而编造改动。拿不到新源码时，它明确报告「无差异 / 待确认」并停止——这是防止文档被臆测内容污染的关键约束。

---

## 7. 复现方式

```bash
cd E:/cnb.cool/supbose/homepage

# 1) 只读校验（本次预演的核心证据）
python .workbuddy/skills/homepage-doc-writer/scripts/validate_docs.py navpanel

# 2) 若要真正做增量更新，先补上本地源码，再对 skill 说：
#    按本项目规范，根据最新源码刷新 navpanel 文档，源码在 <本地路径>
#    只改 <你指定的篇目>，其余不动
```

模式 C 的完整规则见 `SKILL.md`「升级分支 C」；用法见 `USAGE.md` 第 6 节；校验项说明见 `README.md` 第 4 节。
