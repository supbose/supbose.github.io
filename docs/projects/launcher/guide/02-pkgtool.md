---
layout: DocLayout
sidebar: false
title: 'pkgtool 打包出包'
tagline: '图形化制作更新包：分卷 zip + SHA256 + 版本清单，多项目管理'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

pkgtool（crate `qsltd-pkgtool`，可执行文件 `pkgtool.exe`，窗口标题「QsLtd 更新包打包工具」）是面向分发方的图形化打包工具，为 launcherclient 客户端制作消费的更新包：分卷 zip、SHA256 校验值与 version.json 版本清单一键生成。它是旧版 Python 脚本 `versionTools.py` 的纯 Rust GUI 重实现。

界面共六个 Tab：打包 / 历史构建 / 日志 / 必要库 / 设置 / 关于。窗口无边框自绘标题栏、固定 1182×768 居中；打包在后台线程执行，进度与日志经消息通道回传。

## 核心特性

- **五阶段打包流水线**：展开文件清单 → 压缩打包 → 计算校验值 → 切分分卷 → 生成版本清单，阶段条实时显示进度
- **分卷产物**：超过单卷大小（1~2048 MB）自动切成 `{app}_{version}.zip.001/.002…` 并删除完整包；每卷独立 SHA256 写入清单 `part_sha256`
- **多镜像清单**：每个下载前缀生成一份清单（首个 `version.json`，其余 `version_2.json`…），与客户端 `manifest_url` 数组一一对应
- **必要库配置**：内置 7 项逐项开关，可填下载地址、SHA256、最低版本；选择本地安装包后自动计算哈希并改为独立分发包
- **多项目管理**：配置以命名项目形式存进 SQLite，底部栏可新建 / 切换 / 重命名 / 删除项目；停止输入 0.6 秒后逐项自动保存
- **历史构建页**：只读扫描输出目录中的 `{app}_版本.zip*` 产物，提供打开目录、复制清单、清理历史
- **发布策略**：版本号、更新日志、最低允许版本、强制更新开关、应用商店地址随打包写入清单，驱动客户端行为

## 使用场景

- **发布新版本**：填好文件清单与发布信息，一键产出分卷包 + 多镜像清单，上传 CDN 后客户端即可检测到更新
- **补齐运行库**：在「必要库」页勾选 WebView2 等组件或挂上本地安装包，客户端安装完成时自动检测缺失并静默补齐
- **安全补丁强推**：设置页开启强制更新或填最低版本，发布后客户端进入阻断式强制更新屏
- **多产品分发**：一个工具管多个命名项目，各项目独立配置

## 快速上手

### 构建运行

pkgtool 被 workspace 排除，需在其 crate 目录单独构建：

```powershell
cd src-pkgtool
cargo run                  # 开发运行
cargo build --release      # 发布构建（用本 crate 自己的宽松 release profile）
python scripts/build.py --target pkgtool   # 或经统一脚本同步版本号后构建
```

### 打包一次更新

1. **打包页**：填写应用名（决定产物名 `{app}_{version}.zip`，默认 `qsm`）与输出目录，设定单卷大小；用「＋添加文件 / ＋添加目录」登记要分发的内容
2. **设置页**：填写版本号、更新日志、下载前缀（可多个）、最低允许版本、强制更新开关、应用商店地址
3. 点「开始打包」，等待五阶段完成
4. 把分卷与 `version_N.json` 上传到对应 CDN，客户端即可检测到新版本

产物 `version.json` 的字段契约见[命令行与清单契约](/projects/launcher/reference/02-cli-and-manifest.html)。

## 配置

- **packtool.db（SQLite）**：首次运行在 exe 同目录创建，建 `projects` 与 `meta` 两张表并自动生成「默认项目」；检测到旧版单配置文件 `packtool.json` 时自动导入。数据库不可用时降级为内存配置
- **校验规则**：版本号 `x.y` ~ `x.y.z.w`；`min_version` 三段 semver；SHA256 64 位十六进制；自定义库 id 小写字母数字下划线、≤64 字符且不与内置重名

## 五阶段打包的内部流程

pkgtool「打包一次更新」在内部走五个阶段，理解它们才能解释产物齐全性：

```text
1. 登记文件      选择要分发的文件/目录（walkdir 遍历），形成待打包清单
2. 填版本信息    版本号、更新日志、是否强制、min_version、CDN 前缀
3. 分卷压缩      zip 输出，按设定大小切分 .001/.002...
4. 计算校验      整包 sha256 + 每个分卷 part_sha256
5. 生成清单      version.json（+ 多镜像 version_2.json...）
```

产物配对关系（缺一不可）：

| 产物 | 生成阶段 | 消费方 |
| --- | --- | --- |
| `xxx.zip.001` `.002` | 3 | 客户端 `parts.rs` 并发下载 |
| `part_sha256[]` | 4 | 每个分卷单独校验，失败只重下该卷 |
| `sha256` | 4 | 整包校验（解压前） |
| `version.json` | 5 | 客户端 `manifest.rs` 拉取 |

`force_update` 恒写入清单；`min_version` / `store_url` 仅非空时写入。选本地安装包作为内置库时会带 `package` 对象（独立分发包地址按当前镜像前缀生成，含 `zip_sha256` 与分卷信息）。

## 多镜像的清单发布

每个下载前缀生成一份清单：首个 `version.json`，其余 `version_2.json`、`version_3.json`……与客户端 `manifest_url` 数组**顺序一一对应**。发布时务必保证：

1. 所有镜像的清单内容一致（同一版本、同一校验值），否则客户端取到最先成功的那份，行为随网络波动
2. 分卷包在**每个**镜像下都存在，路径与清单里的 `parts` 文件名一致
3. 新增镜像时同步补清单与包，并更新客户端 update.json 的 `manifest_url` 数组顺序

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么 pkgtool 不在 workspace 里？</h4>
    <p>workspace 的 <code>[profile.release]</code> 全局唯一、成员无法覆盖。pkgtool 需要放宽 LTO 与优化级别来规避 rustc 编译 windows-sys 时偶发的访问越界崩溃，所以独立成构建单元。</p>
  </div>
  <div class="faq-item">
    <h4>打包期间能切项目吗？</h4>
    <p>不能。打包进行中禁止切换 / 新建 / 删除项目；删除项目时至少保留一个。</p>
  </div>
  <div class="faq-item">
    <h4>清单里的库能被客户端当命令执行吗？</h4>
    <p>不能。清单只提供包与校验值，静默安装参数固定在客户端代码中；自定义库不下载不执行，只在完成屏列出「前往下载」提示。</p>
  </div>
</div>
