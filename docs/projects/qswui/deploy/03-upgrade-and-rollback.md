---
layout: DocLayout
sidebar: false
title: '03 升级与回滚'
tagline: '组件库版本升级、锁文件与产物一致性、回滚清单与验证'
parent: '/projects/qswui/'
icon: /icons/qswui.svg
stack: 'pnpm + git + npm version'
---

[← 返回 Qsw UI](/projects/qswui/)

## 介绍

Qsw UI 的「升级」涉及两条线：作为消费者升级 `@qingshu/ui` 依赖版本，以及作为维护者发布新版本并同步文档站/CHANGELOG。回滚则是版本或构建产物出问题时回到上一个可用状态。本篇给出升级步骤、锁文件与产物一致性要求、回滚清单与验证方法。VitePress alpha 与 shiki 双版本等升级风险见[限制与错误](/projects/qswui/reference/04-limits-and-errors.html)。

## 核心特性

- **版本双轨** — 组件库版本（`packages/ui` 0.1.0）与仓库整体版本（根 0.0.24-beta.1）独立升级，CHANGELOG 记整体版本。
- **锁文件唯一复现** — `pnpm-lock.yaml` 固定所有依赖（含 shiki 双版本、vitepress alpha 传递依赖），升级后必须提交。
- **构建产物重生成** — 升级组件库后 `dist/` 需重建；整站升级后 `dist-docs-new/`、`dist-h5/` 需重建。
- **git 可回滚** — 版本与源码改动走 git，回滚用 revert/历史 tag；产物不入库（构建生成）。
- **CHANGELOG 留痕** — 每次整体发版在 `CHANGELOG.md` 记录版本、日期与变更 commit。

## 使用场景

- **消费者升级**：业务项目把 `@qingshu/ui` 升到新版本，验证组件无破坏。
- **维护者发版**：改组件 → 提版本 → 构建 → 发 npm → 更新 CHANGELOG 与文档站。
- **升级出问题回滚**：新版本构建失败或运行异常，回到上一版。

## 快速上手

### 消费者升级组件库

```bash
# 业务项目根目录
pnpm update @qingshu/ui
# 或指定版本：pnpm add @qingshu/ui@<version>
```

验证：

1. `node_modules/@qingshu/ui/package.json` 的 version 为目标版本。
2. 重新引入 `style.css` 后页面组件样式正常（token 默认值可能变化）。
3. 关键组件（Button/Modal/Table 等）冒烟测试通过，无 Props 破坏。

若新版本改了 token 默认值，业务自定义覆盖可能需要同步调整——对照新版本的[Design Token 参考](/projects/qswui/reference/02-design-tokens.html)。

### 维护者发版步骤

1. **改组件**：按[组件使用](/projects/qswui/guide/02-using-components.html)与 token/一致性约束完成改动。
2. **提版本**：`pnpm --filter @qingshu/ui version patch`（更新 `packages/ui/package.json` 的 `version`）。
3. **本地全门禁**：`pnpm run check:sync`、`pnpm --filter @qingshu/ui lint:tokens`、`pnpm --filter @qingshu/ui types`、`pnpm --filter @qingshu/ui build`。
4. **发布**：`pnpm --filter @qingshu/ui publish`。
5. **更新整体版本与 CHANGELOG**：若属整体发版，更新根 `package.json` 的 `version` 与 `CHANGELOG.md`（当前整体 `0.0.24-beta.1`）。
6. **重建整站**：`pnpm run build:site`，确认文档站与预览站同步。
7. **提交锁文件**：`pnpm-lock.yaml` 有变化则一并提交。

### 升级依赖（pnpm-lock）

```bash
# 仓库根执行
pnpm install                 # 按锁文件安装（可复现）
pnpm update <pkg>            # 升级指定依赖并更新锁文件
```

注意：VitePress 处于 `2.0.0-alpha.2`，升级时连同其传递依赖（Algolia 客户端、shiki 2.4.2/3.0.0 并存）一起核验；`pnpm update` 后须重跑整站构建验证。

### 回滚清单

| 场景 | 回滚动作 | 验证 |
| --- | --- | --- |
| 消费者升级失败 | 业务项目把 `@qingshu/ui` 降回旧版本（`pnpm add @qingshu/ui@<old>`） | 组件恢复正常 |
| 组件库版本错误 | git revert 版本提交，或直接改 `packages/ui/package.json` 版本后重建 | `pnpm --filter @qingshu/ui build` 通过 |
| 源码改坏 | `git revert <commit>` 或 `git checkout <tag> -- packages/ui` | 三门禁 + build 通过 |
| 锁文件升级出问题 | `git checkout <good-commit> -- pnpm-lock.yaml`，再 `pnpm install` | 构建可复现 |
| 构建产物异常 | 删除 `packages/ui/dist` 等产物目录后重建 | 产物齐全 |
| 整站产物残留 | 删除 `dist-docs-new/`、`dist-h5/` 后 `build:site` 重建 | 无旧页面残留 |

回滚后务必重跑 `pnpm run check:sync` + `lint:tokens` + `types` + `build:site`，确认源码、文档、产物三者一致。

## 配置

| 项 | 值 | 说明 |
| --- | --- | --- |
| 组件库版本源 | `packages/ui/package.json` version | 发布与 npm 版本 |
| 整体版本源 | 根 `package.json` version | CHANGELOG / 文档站口径 |
| 锁文件 | `pnpm-lock.yaml` | 唯一可复现依据 |
| 产物目录 | `packages/ui/dist`、`dist-docs-new/`、`dist-h5/`、`dist-packages/` | 构建生成，不入 git |
| 发布白名单 | `files: ["dist"]` | 只发布 dist |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 升级后样式异常 | token 默认值是否变化 | 对照新版本 token 表，调整业务覆盖 |
| pnpm update 后构建失败 | 锁文件与传递依赖 | vitepress alpha / shiki 双版本需核验，必要时回退锁文件 |
| 回滚后产物仍是新版 | 产物未重建 | 删除 dist 目录后重新 build |
| 版本号对不上 | 看的是哪个 package.json | 库版本看 packages/ui，整体看根 |
| CHANGELOG 漏记 | 是否整体发版 | 整体发版须更新 CHANGELOG.md |

<div class="faq">
  <div class="faq-item">
    <h4>产物要不要提交到 git？</h4>
    <p>不用。<code>dist</code> 类目录是构建生成，由 CI 或本地 build 产出；回滚时删掉重建即可得到与目标版本一致的产物。若仓库当前跟踪了产物，回滚需额外清理。</p>
  </div>
  <div class="faq-item">
    <h4>只升级组件库，文档站版本要跟着改吗？</h4>
    <p>组件库版本（<code>packages/ui</code>）与仓库整体版本（根）独立。仅发组件库时改库版本即可；文档站/CHANGELOG 的整体版本在有整体发版时再动。</p>
  </div>
  <div class="faq-item">
    <h4>回滚会不会破坏三处一致性？</h4>
    <p>若只回滚组件源码而没同步回滚文档页/H5 演示，<code>check:sync</code> 会失败。回滚要连同相关文档与演示一起回到同一版本，再跑校验确认。</p>
  </div>
</div>

构建细节见[构建与发布](/projects/qswui/deploy/01-build-and-publish.html)；风险清单见[限制与错误](/projects/qswui/reference/04-limits-and-errors.html)。
