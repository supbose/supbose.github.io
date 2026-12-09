# 项目文档重构：子项目多页化 + 依赖清单

## Context

用户要求对 homepage 文档站做一次彻底重构：不再依赖现有文档内容，以各源码仓库的实际代码与依赖清单为准，把 8 个产品拆成「可独立构建单元」的专属文档页，每页包含完整介绍与第三方依赖清单（直接依赖 + 关键传递依赖，含版本与用途），并统一格式。已确认：按可独立构建单元拆分（约 14 页）、现有页面全部重写、依赖范围含关键传递依赖。

站点机制（已调研）：
- [config.mjs](file:///e:/cnb.cool/supbose/homepage/docs/.vitepress/config.mjs)：cleanUrls 关闭（子页天然可用 `/projects/qsm/client.html` 访问），nav/sidebar 均空，导航由自定义主题控制
- [site.js](file:///e:/cnb.cool/supbose/homepage/docs/.vitepress/theme/data/site.js)：`projects` 数组是首页与详情页元信息唯一数据源
- [HomeContent.vue](file:///e:/cnb.cool/supbose/homepage/docs/.vitepress/theme/components/HomeContent.vue)：链接固定生成 `/projects/<id>/`，无需改动
- [ProjectHeader.vue](file:///e:/cnb.cool/supbose/homepage/docs/.vitepress/theme/components/ProjectHeader.vue)：从当前页 frontmatter 读元信息，子页可直接复用

## 页面清单（14 页）

| 产品 | 文件 | 说明 |
| --- | --- | --- |
| 聚合音乐 | `docs/projects/qsm/index.md` | 产品总览 + 子项目导航 |
| | `docs/projects/qsm/client.md` | 桌面客户端（frontend + src-tauri） |
| | `docs/projects/qsm/server.md` | musicdl-server 后端 |
| 通用启动器 | `docs/projects/launcher/index.md` | 总览 + 子项目导航 |
| | `docs/projects/launcher/client.md` | launcherclient（src-core + src-windui） |
| | `docs/projects/launcher/pkgtool.md` | src-pkgtool 打包工具 |
| 导航网站 | `docs/projects/navpanel/index.md` | 总览 + 子项目导航 |
| | `docs/projects/navpanel/backend.md` | FastAPI 应用（app/） |
| | `docs/projects/navpanel/frontend.md` | Vanilla TS + Vite 前端（frontend/） |
| 音视频播放器 | `docs/projects/qsplayer/index.md` | 单一 crate 多 bin，页内按 6 个 exe 分节 |
| innokit | `docs/projects/innokit/index.md` | 单一构建单元（gui-rust 配置台） |
| 安全中心 | `docs/projects/qsc/index.md` | APK 主体；udb/qup/scan 以 AAR 形式记入依赖表 |
| rbump | `docs/projects/rbump/index.md` | 单 crate CLI |
| ui-kit | `docs/projects/uikit/index.md` | 单 crate 组件库 |

## 统一页面模板

**子项目页**（client.md / server.md / pkgtool.md / backend.md / frontend.md）：
```markdown
---
title: '<子项目名>'
tagline: '<一句话>'
parent: '/projects/<slug>/'
icon: /icons/<slug>.svg
stack: '…'
---
[← 返回 <产品名>](/projects/<slug>/)

## 介绍
## 核心特性
## 使用场景
## 快速上手        ← 构建运行命令 + 使用示例
## 配置            ← 配置文件/环境变量（如有）
## 第三方依赖      ← 表格：库 | 版本 | 用途；分组标注本地/路径依赖与 features
## 注意事项
```

**产品 index 页**：保留现有 frontmatter + `<ProjectHeader />`，正文 = 项目定位 / 子项目导航（卡片链接到各子页）/ 整体使用流程；原有详细使用说明内容按主题归入对应子页（重写时以代码为准核实，不直接搬运旧文）。

**主题改动（最小）**：[site.js](file:///e:/cnb.cool/supbose/homepage/docs/.vitepress/theme/data/site.js) 为多子项目产品增加可选 `subprojects: [{name, path, desc}]` 字段；index 页用简单 markdown 表格/链接列出子页即可，不新增组件。ProjectHeader 不加改动。

## 依赖提取方法（准确性保障）

- **Rust**：直接依赖取各 `Cargo.toml`；关键传递依赖用 `cargo tree -e normal`（离线、有 lockfile，可直接跑）取 tokio/hyper/rustls/serde 等运行时主干，版本以 `Cargo.lock` 为准
- **Node**：`package.json` + `package-lock.json` / `pnpm-lock.yaml` 取主干传递依赖版本
- **Python**：`requirements.txt` 固定版本 + 关键传递依赖（werkzeug、requests 等）从依赖关系简述
- **Android**：`app/build.gradle.kts` 依赖块 + `libs/` 下 udb/qup/scan AAR（MD5 清单）；传递依赖仅列关键项
- 每条用途优先取清单文件注释，无注释按功能简述；本地/路径依赖单独标注

## 执行步骤

1. **重写 8 个产品 index 页**：5 个并行 general-purpose 代理按仓库分头执行——(a) qsm+musicdl-server 三页；(b) launcher 三页；(c) qsplayer + innokit；(d) siteWeb 三页；(e) qsc + rbump + uikit。每代理任务书含：页面清单、统一模板、依赖提取方法、源码路径、"以代码为准、不搬运旧文档"要求
2. **主题数据**：`site.js` 增加 subprojects 字段；index 页渲染子项目导航
3. **校验**：`npm run docs:build` 通过；抽查 3 个页面的依赖版本与 lockfile/Cargo.toml 一致；检查所有子页返回链接与 index 子项目链接可达（dist/*.html 存在）
4. **记忆更新**：修订 project_memory 中「仅面向最终用户」「5 段结构」两条硬约束为本重构后的新规范

## 验证

- `npm run docs:build` 零报错
- 14 个页面全部生成对应 html；`/projects/qsm/client.html` 等直接访问可达
- 依赖表抽查：qsm client（tauri/serde 版本）、qsPlayer（eframe/libmpv2 版本）、navpanel backend（flask/musicdl 版本）与清单文件逐字一致
