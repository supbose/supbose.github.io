<script setup>
import ProjectDetail from '../ProjectDetail.vue'

const project = {
  name: 'rbump',
  icon: '🔢',
  iconBg: 'linear-gradient(135deg, rgba(165,214,255,0.22), rgba(165,214,255,0.06))',
  tagline: '企业级版本管理工具，纯 Rust 实现、零 Node 依赖，支持单包和 Monorepo',
  tags: ['CLI', 'Rust', '开发者工具', '版本管理'],
  platform: 'Windows / Linux / macOS',
  version: '最新版',
  type: '命令行工具',
  lang: 'Rust'
}
</script>

<template>
  <ProjectDetail :project="project">
    <section class="section-card">
      <h2>项目定位</h2>
      <p>
        rbump 是一款版本号升级工具（独立 Rust 实现，行为对齐原 TS 版工具），用于在发布新版本时快速提升版本号、
        自动提交 Git、打 Tag、推送，并生成 CHANGELOG。
      </p>
      <p>
        整个工具用 Rust 编写，<strong>零 Node.js 依赖</strong>——不依赖 npm、不引入任何 JS 运行时；配置只支持 TOML / YAML 两种格式，
        可同时处理 Node 项目的 <code>package.json</code> 与 Rust 项目的 <code>Cargo.toml</code>。
      </p>
    </section>

    <section class="section-card">
      <h2>背景与目标</h2>
      <p>
        本项目是原 TS 版版本管理工具的 Rust 重写，目标是去掉 Node.js 运行时的依赖，让任何装了 Rust 工具链的机器都能原生编译运行，
        并在行为上与原 TS 版对齐（同时修正了如 <code>rbump patch</code> 被误判为包名等差异）。
      </p>
    </section>

    <section class="section-card">
      <h2>主要功能</h2>
      <ul class="feature-list">
        <li>九种升级类型：major / minor / patch / next / pre-patch / pre-minor / pre-major / as-is / conventional</li>
        <li>双生态：Node 项目（package.json，支持 pnpm / npm 发布）与 Rust 项目（Cargo.toml，toml_edit 保格式写回，支持 cargo publish）</li>
        <li>Monorepo：多包配置、all 批量更新、逐包交互选择</li>
        <li>Git 集成：自动 commit / 打 tag（v{ver} 或 {name}@{ver}）/ 推送，tag 重复检测</li>
        <li>CHANGELOG 生成：conventional commit 解析、emoji 分组、双格式检测与主流平台 commit 链接</li>
        <li>路径模式：<code>rbump ./packages/my-pkg minor</code> 直接指定项目目录</li>
        <li>安全检查与 Dry-run：路径越界校验、发布命令白名单、脏工作区确认、完整预览不落盘</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>适用场景</h2>
      <ul class="feature-list">
        <li>单包或 Monorepo 项目的版本发布流程自动化</li>
        <li>需要自动生成 CHANGELOG、打 Git tag 并推送的发布场景</li>
        <li>没有 Node.js 环境、但希望保留原有版本管理习惯的机器</li>
        <li>同时维护 package.json 与 Cargo.toml 项目的混合工程</li>
        <li>发版前用 Dry-run 预览将要执行的操作、确认无误再落盘</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>核心特点</h2>
      <ul class="feature-list">
        <li>纯 Rust、零 Node/npm/JS 运行时依赖；配置仅 TOML / YAML，由 Rust 原生解析</li>
        <li>Cargo.toml 用 toml_edit 写回，保留注释与格式，不做正则替换</li>
        <li>git 操作通过系统 git CLI 完成，不引入 libgit2</li>
        <li>Dry-run 只读预览（脏工作区仅警告，不阻断）；发布命令走白名单</li>
        <li>配置可用环境变量 RBUMP_CONFIG 显式指定，--show-config 查看合并后的最终配置</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>使用前提</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">构建依赖</div>
          <div class="value">仅 Rust 工具链 1.75+（rustup）与系统 git；Linux / macOS / Windows 均可编译</div>
        </div>
        <div class="info-item">
          <div class="label">配置格式</div>
          <div class="value">仅识别 .rbump.config.toml / .yaml / .yml；明确不支持 JS 生态配置格式</div>
        </div>
        <div class="info-item">
          <div class="label">安装方式</div>
          <div class="value">cargo install --path . 安装到 PATH，或 cargo build --release 取产物</div>
        </div>
        <div class="info-item">
          <div class="label">前置条件</div>
          <div class="value">默认要求工作区干净；如需容忍未提交更改，加 -u / --allow-uncommitted</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>基本操作步骤</h2>
      <ol class="steps">
        <li>安装：cargo install --path . 或从源码 cargo build --release</li>
        <li>单包零配置：在项目根目录执行 rbump patch / minor / major；Rust 项目加 -r 显式指定</li>
        <li>Monorepo：根目录写 .rbump.config.toml，用 rbump cli patch 更新指定包，或 rbump all minor 批量更新</li>
        <li>路径模式：rbump ./packages/my-pkg patch 直接对指定目录执行</li>
        <li>执行前用 rbump -d / --dry-run 预览，确认后正式发版</li>
      </ol>
      <div class="command-table">
        <div class="cmd-row">
          <code>rbump patch</code>
          <div>升级补丁版本，如 1.2.3 → 1.2.4（默认操作 package.json，含 Cargo.toml 的目录加 -r）</div>
        </div>
        <div class="cmd-row">
          <code>rbump minor / major</code>
          <div>升级小版本 / 大版本</div>
        </div>
        <div class="cmd-row">
          <code>rbump</code>
          <div>交互式选择版本类型</div>
        </div>
        <div class="cmd-row">
          <code>rbump -d</code>
          <div>Dry-run 预览模式，只显示将要执行的操作，不落盘</div>
        </div>
        <div class="cmd-row">
          <code>rbump --custom 1.5.0</code>
          <div>指定自定义版本号</div>
        </div>
        <div class="cmd-row">
          <code>rbump -P / --publish</code>
          <div>更新后按配置的白名单命令发布</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>典型应用示例</h2>
      <p>
        场景一（Monorepo 发版）：在根目录配置 [packagePaths]（default / cli / lib）、[git]（tagPrefix = "v"、push = true、changelog = true）与 [publish] 命令，
        先执行 <code>rbump all minor -d</code> 预览，确认后执行 <code>rbump all minor</code>：批量升级版本、按 conventional commit 生成 CHANGELOG、自动 commit、打 v 标签并推送。
      </p>
      <p>
        场景二（单包 RUST 项目）：在含 Cargo.toml 的目录执行 <code>rbump -r patch</code>，toml_edit 会在保留原格式与注释的前提下写回版本号。
      </p>
    </section>

    <section class="section-card">
      <h2>注意事项</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>零配置时默认操作哪个文件？</h4>
          <p>默认操作当前目录的 package.json；含 Cargo.toml 的目录要加 -r 显式指定 Rust 项目模式。完整选项见 rbump --help。</p>
        </div>
        <div class="faq-item">
          <h4>与原 TS 版有哪些差异？</h4>
          <p>配置仅支持 TOML / YAML；Cargo.toml 改用 toml_edit 写回；rbump patch 自动识别为类型、操作 default 包；dry-run 遇脏工作区仅警告（只读不落盘）。</p>
        </div>
        <div class="faq-item">
          <h4>如何验证与排错？</h4>
          <p>用 cargo test（集成测试需要系统 git）、cargo clippy（当前 0 警告）、cargo build --release 验证；新环境入门见 docs/GETTING-STARTED.md，行为规格见 docs/DEVELOPMENT.md。</p>
        </div>
      </div>
      <p class="tip">
        ⚠️ 安全检查默认拒绝在有未提交更改时运行（-u 可跳过），并校验路径不越出项目目录、不覆盖已存在的 Git tag；发布命令走白名单，避免执行任意命令。
      </p>
    </section>
  </ProjectDetail>
</template>

<style lang="less" scoped>
.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 12px;
  margin-top: 8px;
}

.info-item {
  padding: 12px 14px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);

  .label {
    font-size: 12px;
    color: var(--text-mute);
    margin-bottom: 4px;
  }

  .value {
    font-size: 13px;
    color: var(--text-dim);
    line-height: 1.6;
  }
}

.command-table {
  display: grid;
  gap: 8px;
  margin-top: 8px;
}

.cmd-row {
  display: flex;
  gap: 16px;
  padding: 10px 14px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  align-items: center;

  code {
    flex-shrink: 0;
    min-width: 200px;
    text-align: left;
  }

  div {
    font-size: 14px;
    color: var(--text-dim);
  }
}

.faq {
  .faq-item {
    padding: 14px 0;
    border-bottom: 1px solid var(--border);

    &:last-child { border-bottom: none; }

    h4 {
      font-size: 14px;
      color: var(--text);
      margin: 0 0 6px 0;
    }

    p {
      margin: 0;
      font-size: 14px;
      color: var(--text-dim);
      line-height: 1.6;
    }
  }
}

.tip {
  margin-top: 12px;
  padding: 12px 16px;
  background: rgba(147, 197, 253, 0.1);
  border: 1px solid rgba(147, 197, 253, 0.3);
  border-radius: var(--radius-sm);
  color: var(--text-dim);
  font-size: 13px;
}
</style>
