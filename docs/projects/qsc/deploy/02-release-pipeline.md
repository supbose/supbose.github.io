---
layout: DocLayout
sidebar: false
title: '发版流水线与产物分发'
tagline: 'CNB Tag 部署、version.json、GitHub update/ 同步与 Actions 分发到 Releases'
parent: '/projects/qsc/'
icon: /icons/qsc.png
stack: 'CNB .cnb.yml + GitHub Actions + scripts/package_release.py'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 的发版是一条跨三个仓库的自动链路：CNB 仓库 `qingshu.work/Android/qsc` 打 Tag `vX.Y.Z` → 部署事件触发签名构建与 `version.json` 生成 → 把 APK 与 `version.json` 同步到 `github.com/supbose/qsc` 的 `update/` 目录与 `public/update/`（Netlify 站点对外访问）→ 该仓库的 GitHub Actions 监听 `update/**` 推送，创建同名 Release 并上传附件。本篇讲整条流水线的阶段、产物、配置注入、双目录分工与故障处理。本地构建命令见[构建与发布](/projects/qsc/deploy/01-build-and-release.html)，参数注入见[配置注入与查看](/projects/qsc/reference/05-config-injection.html)。

## 核心特性

- **三条 CNB 流水线**：`main: pull_request`（许可校验 + 单测 + Debug 构建，缓存只读）、`main: web_trigger_verify`（手动按钮触发，缓存写回）、`$: tag_deploy.production`（Tag 部署，版本号完全由 Tag 决定）。
- **版本由 Tag 决定**：Tag `vX.Y.Z` 经 `tag_name: $CNB_BRANCH` 映射，流水线 `ver=${tag_name#v}` 解析出 `NEW_VERSION`，`package_release.py --version-name "${NEW_VERSION}"` 写回 `gradle.properties` 与 `release_config.json`，Tag 与产物版本天然一致。
- **version.json**：含 `versionCode`（`major*10000+minor*100+patch`）、`versionName`、`downloadUrl`（相对文件名 `app-{versionName}.apk`）、`fileSha256`、`fileSize`、`isForceUpdate`、`autoUpdate`。
- **双目录分工**：根目录 `update/` → GitHub Actions 分发到 Releases；`public/update/` → Netlify 站点（publish=public）通过 `/update/` 对外访问；CI 把产物复制两份，`paths: ['update/**']` 使 `public/update/` 的变动不单独触发 workflow。
- **update/ 每次全清空**：`rm -rf update/` 后重建，只留本次 APK + `version.json`；`git add -A update/` 让删除历史 APK 也进暂存区，兜底正则拦下预期外文件，同版本重跑内容无变化则跳过提交。
- **PAT 推送触发 Actions**：CI 用 `key.yml` 的 `GITHUB_TOKEN`（fine-grained PAT，`Contents: rw`）经 basic auth 推送，不属于内置 `GITHUB_TOKEN` 的防递归豁免，会正常触发 workflow。
- **安全护栏**：`git ls-remote` 前置探测 GitHub 可达性；token 不进 remote URL / 仓库配置 / 日志；普通快进 push，无 `--force`。

## 使用场景

| 场景 | 入口 | 结果 |
| --- | --- | --- |
| 发新版本 | 打 Tag `vX.Y.Z` → Tag 详情页选 `production` 部署 | 签名 APK + version.json + Release + GitHub Pages 备用源 |
| PR 校验 | 提 PR 到 main | 许可校验 + 单测 + Debug 构建，缓存只读不污染 |
| 手动验证构建 | main 详情页「校验与构建」按钮 | 同 PR 流程但缓存写回 |
| 私有化改后端地址 | key.yml 配裸名 `QSC_BASE_URL` | `package_release.py` 转 `-P`，日志打印注入值 |
| 配置升级策略 | key.yml `QSC_IS_FORCE_UPDATE` / `QSC_AUTO_UPDATE` | 写进 `version.json`，影响客户端升级裁决 |
| 排查升级不到最新版 | 核对 GitHub `update/version.json` 与 CDN 兜底 | 见下方故障表 |

## 快速上手

### 发版步骤

```bash
# 1. 确认 .cnb.yml 改动已推到 CNB main（Tag 必须指向含新阶段的 commit）
# 2. 打 Tag（版本号三段式，与 QSC_VERSION_NAME 规则一致）
git tag v1.7.42
git push origin v1.7.42
# 3. 在 Tag 详情页选 production 环境部署（.cnb/tag_deploy.yml）
# 4. 流水线依次完成：环境自检 → 还原 keystore → 签名构建 → version.json →
#    CNB Release 附件 → 同步源码/产物到 GitHub → 分发 update/ 到 Releases
```

验证：构建日志 `success`；GitHub `supbose/qsc` 的 `update/` 只剩 `app-1.7.42.apk` + `version.json`；`version.json` 的 `versionCode=10742` / `versionName=1.7.42` / `downloadUrl=app-1.7.42.apk` / `fileSha256` 与 APK 一致；Actions 出现同名 Release 并上传两个附件。

### 本地重建版本元数据

```bash
cd "D:/WorkspaceProject/cnb/qingshu.work/Android/qsc"
python3 scripts/package_release.py --no-build --no-sync --version-name 1.7.42
# 日志应打印 isForceUpdate / autoUpdate，据此确认 key.yml 策略字段生效
```

### GitHub 同步阶段的关键脚本（.cnb.yml 片段）

```bash
git ls-remote https://github.com/supbose/qsc.git HEAD >/dev/null   # 前置探测
WORKDIR="$(mktemp -d)"
git clone --depth 1 --branch main https://github.com/supbose/qsc.git "$WORKDIR"
rm -rf "$WORKDIR/update" && mkdir -p "$WORKDIR/update"            # 全清空重建
cp "app/build/outputs/apk/release/app-${NEW_VERSION}.apk" "$WORKDIR/update/"
cp "app/build/outputs/apk/release/version.json" "$WORKDIR/update/"
cd "$WORKDIR"
git add -A update/                                                 # 含删除历史 APK
if git diff --cached --name-only | grep -vE '^update/(version\.json|app-[0-9]+\.[0-9]+\.[0-9]+\.apk)$'; then
  echo "[ERROR] 暂存区出现预期外的文件，中止推送"; exit 1
fi
git diff --cached --quiet && { echo "内容无变化，跳过推送"; exit 0; }
git commit -m "chore(update): 发布 v${NEW_VERSION}（清理历史产物）"
AUTH="AUTHORIZATION: basic $(printf 'x-access-token:%s' "$GITHUB_TOKEN" | base64 -w0)"
git -c http.extraHeader="$AUTH" push origin HEAD:main
```

`NEW_VERSION` 由「从 Tag 解析版本号」阶段 `exports.stdout` 导出，格式为 `vX.Y.Z` 剥掉 `v` 的三段数字。

## 配置

| 配置项 | 来源 | 作用 |
| --- | --- | --- |
| `RELEASE_KEYSTORE_B64` | key.yml | keystore 文件 base64 单行内容，`.cnb.yml` 还原到 `keystore/` |
| `ORG_GRADLE_PROJECT_QSC_KEYSTORE_PASSWORD` / `..._KEY_PASSWORD` | key.yml | Gradle 原生前缀注入签名口令 |
| `GITHUB_TOKEN` | key.yml | 同步产物到 GitHub 的 fine-grained PAT（Contents: rw） |
| `tag_name` / `CNB_BRANCH` / `CNB_TOKEN` | CNB 内置 | Tag 名、分支名与版本回推仓库的令牌 |
| `NEW_VERSION` | 流水线 export | 从 Tag 解析的 `X.Y.Z`，供构建与同步共用 |
| `QSC_CDN_BASE_URL_FALLBACK` | key.yml（建议） | 主 CDN 全失败后的 Pages 兜底下载地址 |
| `QSC_ALT_DOWNLOAD_URLS` | key.yml | 备用下载源，发版时 `.apk` 项转成基地址 |
| `scripts/release_config.json` | 仓库 | 发版基线：`version_name` / `download_url` / `is_force_update` / `auto_update` 等 7 项 |

CI 镜像 `smithmicro/android-build:36`（Gradle 8.13 + Android SDK 36），环境自检阶段探测 JDK 21 与 python3，缺失时 apt 现场补装；`checkLicenses` 依赖 Python，镜像无预装时同样补装。Gradle 缓存卷 `/root/.gradle`：PR 用 copy-on-write-read-only 只读复用，push / tag 用 copy-on-write 构建后写回。

## 注意事项

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `key.yml 缺少 GITHUB_TOKEN` | 密钥仓库未注入 PAT | 在 key.yml 添加 fine-grained PAT（不要在代码仓库加） |
| `git ls-remote` 失败 | CI 容器到 GitHub 不通 | 检查 CNB 网络 / 代理，确认目标仓库存在 |
| `CONFIG_EVENT_EMPTY` | 临时配置的 `api_trigger` 写在顶层 | 嵌到 `main:` 或 `$:` 下 |
| `暂存区出现预期外的文件` | `update/` 下混入非 APK / version.json 的变更 | 看 `git status --short`，确认 `update/` 下只有预期文件 |
| `内容无变化，跳过推送` | 同版本重跑，幂等保护 | 正常，无需处理 |
| 客户端升级不到最新版 | `version.json` 未更新，或 CDN 兜底未配 | 核对 GitHub `update/version.json`，注入 `QSC_CDN_BASE_URL_FALLBACK` |
| Actions 未触发 Release | 推送用了内置 GITHUB_TOKEN，或 `update/**` 未变动 | 确认用 PAT 推送，且根目录 `update/` 被修改 |
| 从 main 直接发版 versionCode 偏低 | `QSC_VERSION_NAME` 是基线，真实发版在 `vX.Y.Z` | 显式传 `--version-name`，否则低于线上导致自升级链路失效 |

::: danger 不要恢复危险写法
历史模板残留的 `web_trigger_github`（`force_commit` + `clear_remote` 同步到别的项目仓库）已于 2026-09-21 删除，`.cnb.yml` 头部有「勿补回」注释。当前同步用普通 `git push`（快进）、作用域限定 `update/`、暂存区白名单校验，三者缺一不可。
:::

::: warning update/ 全清空的代价
每个 APK 约 12–13 MB 永久进 git 历史（删除只影响工作树，历史 blob 仍在，仓库体积不会缩小）；`version.json` 始终指向当前版本，历史 APK 对升级链无用。目标 `main` 若开启分支保护，直推会失败，需改用专用分支或 PR。
:::

发版参数全表见[配置注入与查看](/projects/qsc/reference/05-config-injection.html)，本地构建与 AAR 维护见[构建与发布](/projects/qsc/deploy/01-build-and-release.html)。
