<script setup>
import ProjectDetail from '../ProjectDetail.vue'

const project = {
  name: 'ui-kit (egui)',
  icon: '🧩',
  iconBg: 'linear-gradient(135deg, rgba(121,192,255,0.22), rgba(121,192,255,0.06))',
  tagline: '基于 egui 的独立 UI 组件库，令牌化主题，52 个开箱即用组件',
  tags: ['组件库', 'Rust', 'egui', '开发者工具'],
  platform: '跨平台（egui 支持的系统）',
  version: 'v0.0.1',
  type: 'Rust Library',
  lang: 'Rust + egui 0.37'
}
</script>

<template>
  <ProjectDetail :project="project">
    <section class="section-card">
      <h2>项目定位</h2>
      <p>
        ui-kit 是一套基于 <strong>egui / eframe 0.37</strong> 的独立 UI 组件库，供 Rust 开发者在自己的 egui 应用中复用。
        它是纯 library crate，只提供可复用组件，不含可执行文件与演示程序。
      </p>
      <p>
        设计核心是令牌化主题 + 纯函数组件 + 按需编译：颜色、圆角、尺寸全部收敛在设计令牌里，换肤只改一处；
        每个组件对应独立的 Cargo feature，默认全量引入，也可按业务只选需要的模块。
      </p>
    </section>

    <section class="section-card">
      <h2>背景与目标</h2>
      <p>立项背景：待补充。</p>
      <p>
        目标是让业务侧只做数据映射、视觉细节全部收敛在组件库内，改版只改库、不动业务；
        同时统一 API 约定（默认入口 + *_styled 完整配置 + *Style builder），并把键盘焦点环、触摸热区、文本截断、对比度自适应等交互细节一次性做好。
      </p>
    </section>

    <section class="section-card">
      <h2>主要功能</h2>
      <ul class="feature-list">
        <li>52 个组件分 6 组：foundation 基础、basic 展示、forms 表单、data 数据、overlay 浮层、feedback 反馈</li>
        <li>令牌化主题与换肤：经典 / 提案预设 + 十二节气 × 明暗共 24 套组合（kit::season），可运行时切换并全局过渡</li>
        <li>三套图标方案：painter 自绘 icon、编译期 SVG svg_icon、PUA 字体图标 font_icon</li>
        <li>布局容器 Container：header / aside / main / footer 四区，按直接子元素推导排列方向</li>
        <li>三字重内嵌 HarmonyOS Sans SC 字体，按「内嵌 → 磁盘 → 系统」三级回退</li>
        <li>按需编译：每个组件对应一个 Cargo feature，theme 与 kit::install 始终编译</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>适用场景</h2>
      <ul class="feature-list">
        <li>在 egui / eframe 应用中快速搭建统一风格的界面，避免重复造轮子</li>
        <li>需要换肤 / 多主题（含节气主题、明暗模式）的桌面工具</li>
        <li>大数据量表格 / 列表展示（virtual_table、virtual_list 只构建视口行）</li>
        <li>需要 modal / drawer / popconfirm / toast 等浮层与反馈组件的表单类应用</li>
        <li>在意编译体积、只希望引入部分组件的工程</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>核心特点</h2>
      <ul class="feature-list">
        <li>组件以纯函数为主（fn(ui: &mut Ui, ...) -> Response），不持有业务状态；状态外置、结果经 Response 或返回值回传</li>
        <li>统一 API 约定与尺寸四档，颜色 / 字号走令牌，组件代码不写死色值</li>
        <li>键盘焦点环、触摸热区、文本截断、响应式布局与对比度自适应均已落地</li>
        <li>egui 0.37 的 App 入口是 ui 而非 ctx；install() 同时写入明暗两套样式，避免切系统主题时掉回默认配色</li>
        <li>内置 26 枚 PUA 图标字体（U+E800 起），与自绘 / SVG 图标互补</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>使用前提</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">Rust 工具链</div>
          <div class="value">MSRV 1.99.1，建议 rustup update stable；egui 0.37 换用新文本 / 字体栈，过旧工具链会编译失败</div>
        </div>
        <div class="info-item">
          <div class="label">依赖版本</div>
          <div class="value">egui / eframe / egui_extras（仅 svg 特性）均锁在 0.37；crate 名 egui_ui_kit，统一入口为 kit 模块</div>
        </div>
        <div class="info-item">
          <div class="label">引入方式</div>
          <div class="value">crates.io 版本、git 仓库或本地 path 依赖均可</div>
        </div>
        <div class="info-item">
          <div class="label">集成测试</div>
          <div class="value">要求 full feature；关闭默认 feature 时 Cargo 自动跳过集成测试</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>基本操作步骤</h2>
      <ol class="steps">
        <li>在 Cargo.toml 添加依赖：egui-ui-kit = "0.0.1"（按需可用 git / path 引入）</li>
        <li>在 CreationContext 中先安装内嵌字体，再调用 kit::install(&amp;cc.egui_ctx) 安装主题</li>
        <li>实现 App::ui，用 egui::Panel / CentralPanel 布局（CentralPanel 必须最后）</li>
        <li>调用组件：button / card::card / input::field / tabs::tabs / toast::toast_msg 等</li>
        <li>需要换肤时用 Tokens::store(ctx) 即时生效，或选 ThemePreset / season::ThemeSelection</li>
      </ol>
      <pre><code>use egui_ui_kit::kit::{button::{button, Kind}, card, input, tabs, toast};

if button(ui, Kind::Primary, "保存").clicked() { save(); }
let n = card::card(ui, |ui| { ui.label("内容"); 42 });
input::field(ui, "项目名称", |ui| input::text_field(ui, &amp;mut name, "请输入"));
if tabs::tabs(ui, &amp;mut tab, &amp;["全部", "进行中", "已完成"]) { reload(tab); }
toast::toast_msg(&amp;ctx, "kit_toast", "已保存", true);</code></pre>
    </section>

    <section class="section-card">
      <h2>典型应用示例</h2>
      <p>
        场景一：超大表格——用 <code>table_virtual(ui, &amp;columns, total_rows, viewport_h, ...)</code> 只构建视口行，10 万行与 100 行成本相当。
      </p>
      <p>
        场景二：运行时换肤——用 <code>Tokens::store(ctx)</code> 即时切换主题，或选用十二节气 × 明暗组合；
        由于 install() 已同时写入明暗两套样式，切换系统主题也不会掉回默认配色。
      </p>
      <p>
        场景三：按需编译——关闭默认 feature 后只声明 <code>features = ["button", "input", "table"]</code>，
        组件间内部依赖已在 Cargo.toml 声明（如 virtual_list 自动带 virtual_table），无需手动点名。
      </p>
    </section>

    <section class="section-card">
      <h2>注意事项</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>字体许可有什么要求？</h4>
          <p>内嵌 HarmonyOS Sans SC 采用华为自定义协议（非 MIT）：可随软件嵌入 / 再分发，但不得修改、不得单独销售、须保留版权声明与协议全文，且授权可被撤销，商用前请评估合规风险。</p>
        </div>
        <div class="faq-item">
          <h4>关闭默认 feature 要注意什么？</h4>
          <p>默认启用 full；theme 与 kit::install 始终编译、任何组合下都可用，但集成测试要求 full（关闭后自动跳过）。单 feature 可用 cargo check --lib --no-default-features --features button 验证。</p>
        </div>
        <div class="faq-item">
          <h4>有哪些已知边界？</h4>
          <p>toggle 为纯自绘，不含键盘聚焦与无障碍节点（如需达标改用 egui::Checkbox）；Toast 同一时刻只显示一条（固定 Id），需要堆叠请用独立 Id 的 Vec&lt;Toast&gt;。</p>
        </div>
        <div class="faq-item">
          <h4>如何验证？</h4>
          <p>可复验命令：cargo fmt --all -- --check &amp;&amp; cargo clippy --all-targets -- -D warnings &amp;&amp; cargo test。基线（2026-11-22）全部通过，clippy 0 告警。</p>
        </div>
      </div>
      <p class="tip">
        ⚠️ 需要 ctx 时（弹窗、Toast、request_repaint）先 <code>let ctx = ui.ctx().clone();</code>；Context 内部是 Arc&lt;RwLock&lt;_&gt;&gt;，clone 很便宜且不与 &amp;mut Ui 冲突。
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
  background: rgba(121, 192, 255, 0.1);
  border: 1px solid rgba(121, 192, 255, 0.3);
  border-radius: var(--radius-sm);
  color: var(--text-dim);
  font-size: 13px;
}
</style>
