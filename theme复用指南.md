# theme 模板复用指南

本指南说明如何把本站根目录 `theme/` 这套主题，复用到另一个 VitePress 站点。它是一份**操作与契约文档**，不是重构方案：本站当前代码不作任何改动，照本文在目标站搭建即可。

主题的真实状态是「展示层已独立、数据与构建期仍与本站耦合」。因此复用不是简单复制 `theme/` 目录——直接搬过去会缺少数据源、构建期注入和路由约定，页面会白屏或三栏塌陷。本文把这些依赖逐项拆开，给出三种复用路线和一条推荐的可操作路径。

权威依据：`theme/index.js`、`theme/Layout.vue`、`theme/components/*`、`theme/data/*`、`theme/src/*`、`docs/.vitepress/config.mjs`、`docs/.vitepress/theme/index.js`、`shared/config.js`、`package.json`。本文自身放在仓库根目录，随 `*.md` 同步，但不参与站点发布。

---

## 1. 能复用什么、带不走什么

### 1.1 可直接搬走的展示层

`theme/` 共 26 个文件，其中下面这些只依赖 `vitepress` 和 `vue`，是纯展示层：

- `index.js`：主题入口，extends VitePress 默认主题，注册全局组件与全局属性
- `Layout.vue`：顶栏、主题切换、页脚、地区提示、旧链接兼容
- `components/` 下 8 个组件：首页卡片、文档三栏、文档树、右目录、项目头、图标、变更日志时间轴、地区提示
- `src/` 下 10 个 SCSS + `fonts/` 下 1 个 CSS / 2 个字体：工业深色视觉的全部样式与字体
- `data/ui-state.js`：分类筛选状态（纯 UI 状态，无站点数据）

### 1.2 带不走的本站内容

`data/projects.js`（14 个项目）、`data/site.js`（站点名 / 备案 / 域名 / 分类索引）本质是**内容**而非主题。它们必须替换成使用方自己的数据，否则新站会显示本站的项目列表和备案号。

### 1.3 三类必须先处理的耦合

| 耦合 | 位置 | 不处理会怎样 | 本文对应章节 |
| --- | --- | --- | --- |
| 数据层依赖 | `theme/data/site.js` 反向 import 仓库根 `shared/config.js` | 复制到新站后找不到模块，构建失败 | 第 4.1 节 |
| 构建期依赖 | `docs/.vitepress/config.mjs` 的 `scanProjectDocs` / `parseChangelog` / `syncProjectLinks` / `sidebar` 注入 | 文档树、右目录、项目字段、变更日志全部为空或报错 | 第 4.2 节 |
| 硬编码路径 | 组件与配置里的 `/projects/`、图标路径、域名、旧链接兼容 | 路由匹配不到项目、图标 404、链接错站 | 第 4.3 节 |

### 1.4 三种复用路线

| 方案 | 做法 | 复用范围 | 工作量 | 适用 |
| --- | --- | --- | --- | --- |
| A · 仅抽样式包 | 只取 `src/` 的 SCSS + tokens + 字体，做成独立 npm 包 | 视觉风格，布局自己写 | 最小 | 只想要这套工业深色视觉 |
| B · 完整主题 + 配置模板 | 搬 `theme/`，数据改为注入，config 逻辑抽成可复用模块，路径参数化 | 项目卡片 + 三栏文档 + 视觉 | 中等 | 复用到另一个「项目主页 + 文档站」形态的站（**推荐**） |
| C · 配置驱动通用主题 | 在 B 基础上把项目数据、路由前缀、文档树规则全部参数化成 themeOptions | 多站通用 | 最大 | 面向多个站点长期复用，需要良好 API 设计 |

本文第 5 节按方案 B 展开；A 只需取 `src/` 与 `fonts/`，C 在 B 的基础上把第 4 节的常量改成配置项即可。

---

## 2. 主题目录与职责

```
theme/
├── index.js                      主题入口：extends 默认主题 + 注册全局组件/属性
├── Layout.vue                    顶栏 / 主题切换 / 页脚 / 地区提示 / 旧链接兼容
├── components/
│   ├── HomeContent.vue           首页：Hero + 项目网格 + 分类索引
│   ├── ProjectHeader.vue         详情页通栏 Hero（图标 / 链接 / 开源徽章）
│   ├── ProjectIcon.vue           统一图标渲染（emoji / 图片自动识别）
│   ├── DocLayout.vue             文档页布局：返回链接 + Hero + 三栏
│   ├── DocTree.vue               左文档树（读 frontmatter.projectDoc）
│   ├── DocToc.vue                右目录（读 frontmatter.pageHeads）
│   ├── ChangeLogTimeline.vue     更新日志时间轴（读 frontmatter.changelog）
│   └── RegionPrompt.vue          国内/国外站地区提示（依赖 /api/geo）
├── data/
│   ├── projects.js               项目数组纯数据（Node 可导入，config 与前端共用）
│   ├── site.js                   站点信息 + 分类索引，re-export projects
│   └── ui-state.js               UI 筛选状态（reactive 单例）
├── fonts/
│   ├── fonts.min.css             精简字体声明（替换 VitePress 默认 fonts.css）
│   ├── inter-roman-latin.woff2   Inter 兜底字体
│   └── verse-calligraphy.woff2   装饰字体
└── src/
    ├── theme.scss                样式入口：@use 顺序即级联顺序，勿调整
    ├── 00-tokens.scss            设计令牌（色板 / 间距 / 字号 / 圆角）
    ├── 01-base.scss              基础与重置
    ├── 02-code.scss              代码块
    ├── 03-layout.scss            页面骨架
    ├── 04-doc.scss               文档排版
    ├── 05-vp-overrides.scss      VitePress 默认样式覆盖
    ├── 06-components.scss        组件样式
    ├── 07-doc-page.scss          文档页表格与卡片角标
    └── 08-final.scss             终局覆盖
```

**入口约定**：VitePress 固定读取 `docs/.vitepress/theme/index.js`。本站该文件只有一行转发：

```js
// docs/.vitepress/theme/index.js
export { default } from '../../../theme/index.js'
```

复用时保留这个薄转发层，把 `theme/` 放到目标站的合适位置后改这一行路径即可；不要在转发层里写主题逻辑。

### 2.1 `theme/index.js` 注册的全局能力

全局属性（供组件读取）：

| 属性 | 来源 | 用途 |
| --- | --- | --- |
| `$site` | `data/site.js` 的 `site` | 站点名 / 备案 / 域名 |
| `$projects` | `data/site.js` 的 `projects` | 项目列表 |
| `$homeCategories` | `data/site.js` 的 `homeCategories` | 首页功能分类索引 |
| `$navCategories` | `data/site.js` 的 `navCategories` | 首页侧边分类筛选 |

全局组件：`ProjectHeader`、`ProjectIcon`、`HomeContent`、`DocLayout`、`ChangeLogTimeline`。

注意：`RegionPrompt.vue` **不在** `index.js` 的全局注册里，它由 `Layout.vue` 直接引用。复用时若不需要地区提示，从 `Layout.vue` 移除引用即可，不影响其余功能。

---

## 3. 最小依赖与构建配置

目标站 `package.json` 需要的依赖（版本取本站实测值）：

```json
{
  "type": "module",
  "dependencies": { "vue": "^3.5.46" },
  "devDependencies": {
    "vitepress": "^1.6.4",
    "sass": "^1.109.0"
  }
}
```

主题运行依赖下面四项配置，缺一项就会出现样式或数据异常。它们都在 `config.mjs` 里：

| 配置项 | 位置 | 作用 | 缺失后果 |
| --- | --- | --- | --- |
| `__APP_VERSION__` | `vite.define` | 把 `package.json.version` 注入为全局常量，`site.js` 用它显示版本号 | 浏览器报 `__APP_VERSION__ is not defined` |
| 字体 alias | `vite.resolve.alias` | 把 VitePress 默认 `./styles/fonts.css` 替换为 `theme/fonts/fonts.min.css` | 字体变成默认栈，产物多出约 550KB 字体 |
| Sass 现代 API | `vite.css.preprocessorOptions.scss.api = 'modern-compiler'` | 避免 legacy-js-api 弃用告警 | 仅告警，不影响功能 |
| `emptyOutDir: false` | `vite.build` | 跳过自动清理直接覆盖（适配有删除保护的环境） | 某些沙箱环境构建被拦 |

四项的真实写法见 `docs/.vitepress/config.mjs` 的 `vite` 段，原文复制即可。

另外三项顶层配置也是主题正常工作的前提：

- `cleanUrls: false`：`index.md` 产物为目录索引页，功能页为真实 `.html`。开启会让 SPA 回退误返首页、GitHub Pages 404。
- `ignoreDeadLinks: true`：本站链接多，构建不做死链校验——代价是自己核对链接。
- `appearance: false`：关闭 VitePress 自带的 `html.dark` 切换，改用主题自己的 `data-theme` 工业深色机制。

---

## 4. 三类耦合逐项拆解

### 4.1 数据层：`site.js` 反向依赖 `shared/config.js`

`theme/data/site.js` 顶部有：

```js
import { domains, beianQuery } from '../../shared/config.js'
```

`shared/config.js` 是仓库根的跨运行时共享配置，导出 `domains`、`allowedOrigins`、`chinaRegionCodes`、`beianQuery`，被站点前端和两个边缘函数（EdgeOne / Netlify）共用。它约束「只能放字面量与纯派生值，禁止 import 框架」。

复用有两种处理：

- **方案 B-1（保留共享真源）**：把 `shared/config.js` 一并复制到目标站同层目录，改其中的域名、备案查询 URL。适合目标站也要部署国内/国外双站并使用 `/api/geo`。
- **方案 B-2（就地内联）**：若目标站是单站、无地区切换，直接把 `site.js` 里的 `domains` / `beianQuery` 换成目标站自己的字面量，删掉这行 import。最省事，推荐先用这个跑通。

无论哪种，`site.js` 里的这些内容必须换成目标站自己的：

| 字段 | 本站值 | 说明 |
| --- | --- | --- |
| `author` / `name` | `supbose` / `projects` | 站点署名与品牌名 |
| `version` | `__APP_VERSION__` | 保留，从目标站 `package.json` 注入 |
| `icp` / `police` | 本站备案号 | 无备案则留空字符串，页脚不显示 |
| `icpQueryUrl` / `policeQueryUrl` | `beianQuery.*` | 备案查询入口 |
| `domains` | 本站三域名 | 单站可简化或删除，见 4.3 |
| `githubUrl` | `https://github.com/supbose` | 页脚徽章跳转 |

`homeCategories` 和 `navCategories` 是首页分类索引，内容全指向本站项目 id，必须整体重写或清空。

### 4.2 构建期：`config.mjs` 的四个函数

主题组件本身不扫描文件，所有文档结构由 `config.mjs` 在构建期注入 frontmatter。这四段逻辑必须搬到目标站：

| 函数 / 常量 | 作用 | 产出 | 被谁消费 |
| --- | --- | --- | --- |
| `scanProjectDocs()` | 扫描 `docs/projects/<id>/` 下 md，按顶层页与一级子目录分组 | `projectDocs`（top / groups / heads） | 注入到 `frontmatter.projectDoc` 与 `.pageHeads` |
| `parseChangelog()` | 解析仓库根 `CHANGELOG.md` 的版本 / 分类 / 提交 | `changelog` 数组 | 注入到 `changelog.md` 的 `frontmatter.changelog` |
| `syncProjectLinks()` | 作为 `transformPageData`，按页注入项目字段 | 多个 frontmatter 字段 | `ProjectHeader` / `DocTree` / `DocToc` / `ChangeLogTimeline` |
| `sidebar` 生成循环 | 从 `projects` 生成每个项目的侧边栏 | VitePress `themeConfig.sidebar` | 默认侧栏（项目页另用 DocLayout 三栏） |

配套常量：`SUBDIR_LABELS`（子目录中文名，含 `license: '开源协议'`）、`TOP_EXCLUDE`（顶层排除 `index.md`/`deps.md`/`readme.md`）、`PROJECT_FIELD_MAP`、`OVERVIEW_FIELD_MAP`、`COMMIT_BASE`、`CHANGELOG_TONES`。

`syncProjectLinks` 注入的字段映射如下，这是主题与构建配置之间的**数据契约**，改名会同步失效：

| 来源 | 注入到 frontmatter | 注入范围 |
| --- | --- | --- |
| `projects.github/download/website/version/platform/type` | 同名键 | 所有项目页 |
| `projects.lang` | `stack` | 所有项目页 |
| `projects.icon` / `tags` | 同名键 | 所有项目页 |
| `projects.detailTitle` | `title` | 仅总览页 |
| `projects.tagline` | `tagline` | 仅总览页 |
| `projectDocs[id].top/groups` | `projectDoc` | 所有项目页 |
| `projectDocs[id].heads[当前页]` | `pageHeads` | 所有项目页 |
| `changelog` | `changelog` | 仅 `changelog.md` |

刻意**不注入**的字段：`iconBg`（首页卡片渐变与详情页透明底语义不同）、`headerIcon` / `headerIconLarge` / `headerIconSize`（仅 md 里用）。

搬法：把 `config.mjs` 中从 `import { projects }` 到 `syncProjectLinks` 定义结束的部分整体复制到目标站 `config.mjs`，改项目数据来源路径和 `COMMIT_BASE`，再确认 `transformPageData: syncProjectLinks` 已挂上。

### 4.3 硬编码路径与运维约定

下表是组件和配置里写死的本站专属值，复用时逐项替换。方案 C 应把它们收敛成 themeOptions。

| 类别 | 位置 | 写死内容 | 替换为 |
| --- | --- | --- | --- |
| 路由前缀 | `DocLayout.vue`、`DocTree.vue`、`HomeContent.vue`、`ProjectHeader.vue`、`Layout.vue` | `/projects/<id>/` | 目标站路由前缀，或抽成 `basePath` 配置 |
| 项目匹配 | `DocLayout.vue`、`ProjectHeader.vue` | 从 `route.path` 正则取 `/projects/([^/]+)` | 与新前缀一致 |
| 头部图标回退 | `ProjectHeader.vue` | `/icons/<id>-header.png` | 目标站图标目录约定 |
| 卡片图标 | `projects.js` 各条目 | `/icons/<id>-small.png` | 目标站图标路径 |
| 开源协议页 | `ProjectHeader.vue` | `/projects/<id>/license/PROJECT_NOTICE.html` | 新前缀 |
| 旧链接兼容 | `Layout.vue` | `/#/qsm` → `/projects/qsm/` | 目标站是否有历史 hash 路由；无则删除该段 |
| 域名切换 | `Layout.vue`、`RegionPrompt.vue` | `site.domains.*` | 目标站域名或单站简化 |
| 地区接口 | `RegionPrompt.vue` | `/api/geo`、GitHub Pages 跨站调用 foreign 域 | 目标站边缘函数地址；无则移除地区提示 |
| 本地存储键 | `RegionPrompt.vue` | `supbose-region-prompt-ts` | 改品牌前缀，避免与本站同域共存时冲突 |
| 顶栏品牌 | `config.mjs` | `siteTitle: 'projects<span class="gp-dot">.</span>'` | 目标站品牌 HTML |
| favicon | `config.mjs` 的 `head` | `/favicon.svg`、`/favicon.ico` | 目标站图标 |
| 提交链接 | `config.mjs` 的 `COMMIT_BASE` | `https://cnb.cool/supbose/homepage` | 目标站仓库地址 |

---

## 5. 复用步骤（方案 B）

以下按「从零到跑通」排序，每步给验证方式。

### 第 1 步：准备目标站骨架

在目标站建好 VitePress 目录，并把 `theme/` 复制过去：

```bash
mkdir -p docs/.vitepress/theme
cp -r <本站>/theme <目标站>/theme
cp -r <本站>/shared <目标站>/shared   # 走方案 B-1 时
```

写转发层 `docs/.vitepress/theme/index.js`：

```js
export { default } from '../../../theme/index.js'
```

验证：文件存在且路径解析到 `theme/index.js`。

### 第 2 步：装依赖并配置构建项

按第 3 节写 `package.json` 和 `config.mjs` 的 `vite` 段、顶层三项配置。

验证：`npm run docs:dev` 能启动且浏览器控制台无 `__APP_VERSION__ is not defined`。

### 第 3 步：替换数据层

- 用目标站的项目数组替换 `theme/data/projects.js`，字段按第 6.1 节契约填写
- 用目标站信息替换 `theme/data/site.js` 的 `site` / `homeCategories` / `navCategories`
- 走方案 B-2 时，删掉 `site.js` 的 `shared/config.js` import，就地写域名字面量

验证：`node -e "import('./theme/data/projects.js').then(m=>console.log(m.projects.length))"` 输出目标站项目数。

### 第 4 步：搬构建期逻辑

把 `config.mjs` 的 `scanProjectDocs` / `parseChangelog` / `syncProjectLinks` / sidebar 循环复制过去，改数据来源路径和 `COMMIT_BASE`。

验证：构建后在 dist 的某个项目页 HTML 里搜 `"projectDoc"`，能看到该项目的文档树数据。

### 第 5 步：处理硬编码路径

按第 4.3 节表格逐项替换。不需要的功能（地区提示、旧链接兼容、国外站切换）直接删引用，比保留空配置更稳。

验证：首页卡片点击跳到目标站项目页；项目页三栏正常显示（左树 + 正文 + 右目录），不是塌成两栏。

### 第 6 步：按契约写内容

用第 7 节的 frontmatter 和组件标签写首页与项目文档。

验证：`npm run docs:build` 通过；随机抽一页看左树、右目录、Hero 是否都有内容。

### 第 7 步：视觉回归

对照本站确认：表格撑满正文栏、圆角 5px、左边框 1px 细线、表头电青下划线 2px、卡片 L 形角标 14×14。样式都在 `src/` 里，若目标站视觉有差异，先查第 3 节的字体 alias 是否生效。

---

## 6. 使用方数据契约

### 6.1 `projects.js` 条目字段

`projects.js` 必须是纯数据、无 Vite define，因为它同时被 `config.mjs` 在 Node 环境导入和前端导入。一条完整条目：

```js
{
  id: 'qsm', name: 'QSM', fullName: '聚合音乐',
  desc: '多音源搜索 / 在线播放 / 一键下载',
  tags: ['桌面端', 'Windows', 'Tauri'], accent: 'var(--accent-fixed)',
  icon: '/icons/qsm-small.png',
  github: 'https://cnb.cool/supbose/qsm',
  download: '', website: 'https://qsm.us.ci/',
  version: 'v1.1.5',
  detailTitle: '聚合音乐 (QSM)',
  tagline: '聚合多个音乐源，一站式搜索、播放与下载的桌面音乐客户端',
  subprojects: [],
  iconBg: 'linear-gradient(135deg, var(--tag-blue-g1), var(--tag-blue-g2))',
  platform: 'Windows x64',
  type: '桌面应用',
  lang: '前端 Vue3 / 后端 Rust + Python',
  openSource: { license: 'PolyForm-Noncommercial-1.0.0', notice: '仅供开发学习使用' },
}
```

| 字段 | 必填 | 消费方 | 说明 |
| --- | --- | --- | --- |
| `id` | 是 | 全站 | 同时用于路由 `/projects/<id>/` 和文档扫描目录名，须与 `docs/projects/<id>/` 一致 |
| `name` / `fullName` | 是 | 首页卡片 / 侧栏 / 面包屑 | 简称与全称 |
| `desc` / `tags` / `accent` | 是 | 首页卡片 | 描述、标签、强调色（CSS 变量或色值） |
| `icon` | 是 | 首页卡片 | emoji 或图片路径；本地图片放 `docs/public/icons/`，走 `/icons/...` |
| `github` / `download` / `website` | 否 | 详情页按钮 | 留空字符串则不显示 |
| `version` | 是 | 详情页 | 真源取目标项目自身的清单文件 |
| `detailTitle` / `tagline` | 是 | 详情页 Hero | 仅总览页注入，子页标题不受影响 |
| `subprojects` | 否 | 侧栏 | `[{name, path, desc}]`，空数组表示无子项目页 |
| `iconBg` | 否 | 首页卡片 | 渐变字符串；只影响首页，不影响详情页 |
| `platform` / `type` / `lang` | 建议 | 详情页 | `lang` 注入为 frontmatter 的 `stack`；`type` 需含分类关键词才能进入筛选 |
| `openSource` | 否 | Hero 徽章 / 左树协议分组 | `{license, notice}`；不填则整项跳过 |

分类筛选依赖 `type` 字段关键词（`ui-state.js` 的 `matchType`）：含「桌面」进桌面、含「Web」进 Web、含「移动」进移动、匹配 `工具|命令行|Library` 进工具；都不匹配则只在「全部」出现。

### 6.2 首页图标散点

`HomeContent.vue` 用 `scatterPoints` 动态分配图标坐标（手绘坐标 + 超出项挑空位）。新增项目后必须确认坐标数量够用：不要改成 `scatter[i % scatter.length]`（图标重叠）或裸 `scatter[i]`（越界时 SSR 崩溃）。

### 6.3 组件读取的 frontmatter 字段

| 组件 | 读取字段 | 来源 |
| --- | --- | --- |
| `ProjectHeader` | `title` / `tagline` / `icon` / `iconBg` / `headerIcon` / `headerIconLarge` / `headerIconSize` / 三个链接 / `version` / `platform` / `type` / `stack` | md 写 + `syncProjectLinks` 注入 |
| `DocTree` | `projectDoc`（top / groups） | `syncProjectLinks` 注入 |
| `DocToc` | `pageHeads`（当前页 h2 列表） | `syncProjectLinks` 注入 |
| `ChangeLogTimeline` | `changelog`（版本数组） | `syncProjectLinks` 注入到 `changelog.md` |

`headerIcon`、`headerIconLarge`、`headerIconSize` 只在 md 的 frontmatter 里写，`projects.js` 没有这些字段，构建期也不会注入。图标源图边长须 ≥ 显示尺寸 ×2（80px 显示用 192×192 即可），否则模糊。

---

## 7. 内容侧约定

主题对 Markdown 的写法有一套约定，内容不符合时布局会异常。要点：

- 所有项目页与四类文章都写 `layout: DocLayout` + `sidebar: false`；正文不得写 `#` 一级标题（Hero 已渲染 h1），首标题从 `##` 开始。
- 四类文章写 `parent: '/projects/<id>/'`、`icon`，正文首行写 `[← 返回项目名](/projects/<id>/)`。
- 站内链接写真实 `.html` 路径（本站 `cleanUrls: false`），跨页一律绝对路径。
- 提示块用 `::: tip ... :::` 或 `<p class="tip tip-<id>">`，不要用未注册的 `<Tip>`。
- 表格沿用普通 Markdown 写法即可，样式由 `src/07-doc-page.scss` 全局接管，不要在 md 里写 `<style>` 或内联颜色。

完整写作规范见仓库根的 `文档写作约定.md`，新项目接入清单见其第 8 节。

---

## 8. 验证清单

复用完成后逐项核对：

- [ ] `npm run docs:dev` 启动无控制台报错，尤其无 `__APP_VERSION__`
- [ ] `npm run docs:build` 通过，产物字体只有 1 份（alias 生效）
- [ ] 首页项目卡片显示目标站项目，点击跳转到目标站项目页
- [ ] 项目页三栏齐全：左文档树 + 正文 + 右目录
- [ ] 左树按 guide/reference/deploy/dev 分组，新增文章自动出现
- [ ] 右目录列出当前页 h2，点击可跳转
- [ ] 详情页 Hero 显示目标站项目名 / 图标 / 链接 / 版本
- [ ] 表格撑满正文栏、圆角 5px、左边框 1px 细线、表头电青下划线
- [ ] 卡片 L 形角标 14×14、圆角 5px
- [ ] 移动端（390px）与平板（820px）下表格不撑破页面，宽表由横向滚动兜底
- [ ] 无本站残留：域名、备案号、项目名、`supbose` 字样、旧链接兼容段

---

## 9. 常见坑

| 现象 | 根因 | 做法 |
| --- | --- | --- |
| 浏览器报 `__APP_VERSION__ is not defined` | `config.mjs` 缺 `vite.define` | 按第 3 节补上，从目标站 `package.json` 注入 |
| 项目页三栏塌成两栏 / 正文挤成窄列 | 路由前缀不匹配，`DocLayout` 找不到当前项目 | 统一第 4.3 节的前缀与 `route.path` 正则 |
| 左文档树、右目录全空 | 没搬 `config.mjs` 的 `scanProjectDocs` / `syncProjectLinks`，或 `transformPageData` 没挂 | 按第 4.2 节搬四个函数并挂载 |
| 首页显示本站项目 | 没替换 `data/projects.js` 与 `site.js` 的分类索引 | 按第 4.1 节替换数据层 |
| 构建报找不到 `shared/config.js` | 复制了 `site.js` 但没复制 `shared/` | 走 B-1 补 `shared/`，或走 B-2 删 import 就地内联 |
| 字体体积暴涨 | 字体 alias 没生效，用了 VitePress 默认 fonts.css | 按第 3 节配 `vite.resolve.alias` |
| 首页两个图标重叠 / SSR 报 `reading 'x' of undefined` | 项目数超过 `scatterPoints` 坐标，用了取模或裸索引 | 用 `scatterPoints` 动态分配，勿回退 |
| 表格右侧留白或列宽失控 | 在 md 里改了表格写法或写了内联样式 | 恢复普通 Markdown 表格，样式交给 `src/07-doc-page.scss` |
| 表格左边框比内部竖线粗 | 外框与首列单元格边框叠加成 2px | 左边框只由首列单元格提供，table 设 `border-left: 0` |
| 地区提示在单站反复弹出 | `site.domains` 仍是本站多域名，或 `/api/geo` 不可用 | 单站直接移除 `RegionPrompt`，或按 4.3 改域名与接口 |
| 链接点开 404 | 写了 `.md` 或路径大小写不符 | 写真实 `.html` 路径并核对文件 |
