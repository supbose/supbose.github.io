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
      <h2>项目简介</h2>
      <p>
        rbump 是一款版本号升级工具，用于在发布新版本时快速 bump（提升）版本号、
        自动提交 Git、打 Tag、推送，并生成 CHANGELOG。
      </p>
      <p>
        整个工具用 Rust 编写，<strong>零 Node.js 依赖</strong>——不依赖 npm、
        不引入任何 JS 运行时。配置只支持 TOML / YAML 两种格式。
        可以同时处理 Node 项目的 <code>package.json</code> 和 Rust 项目的 <code>Cargo.toml</code>。
      </p>
    </section>

    <section class="section-card">
      <h2>安装</h2>
      <p>只要你的机器有 Rust 工具链，一条命令就能装好：</p>
      <pre><code># cargo install rbump
# 之后直接使用 rbump 命令</code></pre>
      <p>或者从源码编译：</p>
      <pre><code># git clone 仓库地址
# cd rbump
# cargo build --release
# # 产物在 target/release/rbump(.exe)</code></pre>
    </section>

    <section class="section-card">
      <h2>常用命令</h2>
      <div class="command-table">
        <div class="cmd-row">
          <code>rbump patch</code>
          <div>升级补丁版本，如 1.2.3 → 1.2.4</div>
        </div>
        <div class="cmd-row">
          <code>rbump minor</code>
          <div>升级小版本，如 1.2.3 → 1.3.0</div>
        </div>
        <div class="cmd-row">
          <code>rbump major</code>
          <div>升级大版本，如 1.2.3 → 2.0.0</div>
        </div>
        <div class="cmd-row">
          <code>rbump</code>
          <div>交互式选择版本类型</div>
        </div>
        <div class="cmd-row">
          <code>rbump -r patch</code>
          <div>显式指定 Rust 项目模式（操作 Cargo.toml）</div>
        </div>
        <div class="cmd-row">
          <code>rbump -d</code>
          <div>Dry-run 预览模式，只显示将要执行的操作，不落盘</div>
        </div>
        <div class="cmd-row">
          <code>rbump --custom 1.5.0</code>
          <div>指定自定义版本号</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>版本升级类型</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">patch</div>
          <div class="value">z 位 +1，修复为主</div>
        </div>
        <div class="info-item">
          <div class="label">minor</div>
          <div class="value">y 位 +1，新功能兼容</div>
        </div>
        <div class="info-item">
          <div class="label">major</div>
          <div class="value">x 位 +1，破坏性变更</div>
        </div>
        <div class="info-item">
          <div class="label">pre-patch / pre-minor / pre-major</div>
          <div class="value">预发布版本</div>
        </div>
        <div class="info-item">
          <div class="label">as-is</div>
          <div class="value">保持版本号不变</div>
        </div>
        <div class="info-item">
          <div class="label">conventional</div>
          <div class="value">根据 conventional commit 自动判断类型</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>Monorepo 支持</h2>
      <p>多包项目根目录创建 <code>.rbump.config.toml</code>：</p>
      <pre><code>[packagePaths]
default = "package.json"
cli = "packages/cli/package.json"
lib = "packages/lib/package.json"

[git]
tagPrefix = "v"
push = true
changelog = true</code></pre>
      <div class="command-table">
        <div class="cmd-row">
          <code>rbump cli patch</code>
          <div>只升级 cli 这个包</div>
        </div>
        <div class="cmd-row">
          <code>rbump all minor</code>
          <div>批量升级所有包的 minor 版本</div>
        </div>
        <div class="cmd-row">
          <code>rbump all</code>
          <div>逐包交互式选择版本类型</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>安全与保护</h2>
      <ul class="feature-list">
        <li>路径越界校验：防止配置里指向项目目录外的文件</li>
        <li>脏工作区检查：默认拒绝在有未提交更改时运行（可用 <code>-u</code> 跳过）</li>
        <li>Dry-run 模式：<code>-d</code> 预览将要做什么，不会实际修改任何文件</li>
        <li>Tag 重复检测：不会覆盖已存在的 Git tag</li>
      </ul>
    </section>
  </ProjectDetail>
</template>

<style lang="less" scoped>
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
</style>
