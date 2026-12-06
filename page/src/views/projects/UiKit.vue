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
      <h2>项目简介</h2>
      <p>
        ui-kit 是一套基于 <strong>egui / eframe 0.37</strong> 的独立 UI 组件库，
        供 Rust 开发者在自己的 egui 应用中复用。它只提供可复用的组件，
        不含可执行文件与演示程序——纯 library crate。
      </p>
      <p>
        设计核心理念是 <strong>令牌化主题 + 纯函数组件 + 按需编译</strong>。
        颜色、圆角、尺寸全部收敛在设计令牌里，换肤只改一处；
        每个组件是独立的 Cargo feature，默认全量引入，也可按业务只选需要的模块。
      </p>
    </section>

    <section class="section-card">
      <h2>快速集成</h2>
      <p>在 Rust 项目的 <code>Cargo.toml</code> 中添加依赖：</p>
      <pre><code>[dependencies]
egui-ui-kit = "0.0.1"</code></pre>
      <p>应用初始化时安装主题和字体：</p>
      <pre><code>eframe::run_native("my-app", options, Box::new(|cc| {
    // 安装令牌 + 全局样式 + 控件四态
    kit::install(&cc.egui_ctx);
    Ok(Box::new(App::default()))
}))</code></pre>
    </section>

    <section class="section-card">
      <h2>组件调用示例</h2>
      <pre><code>use egui_ui_kit::kit::{button, card, input, tabs};

// 按钮
if button(ui, Kind::Primary, "保存").clicked() { save(); }

// 卡片（闭包返回什么，card 就返回什么）
let n = card::card(ui, |ui| { ui.label("内容"); 42 });

// 表单
input::field(ui, "项目名称", |ui| {
    input::text_field(ui, &mut name, "请输入")
});

// 页签
if tabs::tabs(ui, &mut tab, &["全部", "进行中", "已完成"]) {
    reload(tab);
}</code></pre>
    </section>

    <section class="section-card">
      <h2>组件总览（52 个）</h2>
      <div class="feature-grid">
        <div class="feature-group">
          <h4>foundation 基础</h4>
          <p>font_icon · fonts · icon · season · space · svg_icon</p>
        </div>
        <div class="feature-group">
          <h4>basic 展示</h4>
          <p>alert · avatar · badge · breadcrumb · button · card · collapse · container · descriptions · divider · empty · result · tag · tabs · timeline</p>
        </div>
        <div class="feature-group">
          <h4>forms 表单</h4>
          <p>cascader · checkbox · date_picker · form · input · input_number · input_otp · radio · rate · select · slider · transfer</p>
        </div>
        <div class="feature-group">
          <h4>data 数据</h4>
          <p>list · menu · pagination · progress · skeleton · steps · table · tree · virtual_list · virtual_table</p>
        </div>
        <div class="feature-group">
          <h4>overlay 浮层</h4>
          <p>backtop · drawer · dropdown · modal · popconfirm · tooltip</p>
        </div>
        <div class="feature-group">
          <h4>feedback 反馈</h4>
          <p>message · spin · toast</p>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>按需编译</h2>
      <p>默认启用 <code>full</code>（全部组件）。只引入需要的模块可以减小编译体积：</p>
      <pre><code>[dependencies]
egui-ui-kit = { version = "0.0.1", default-features = false,
  features = ["button", "input", "table"] }</code></pre>
      <p>每个组件对应一个 Cargo feature（与子模块同名），组件间的内部依赖已自动声明。</p>
    </section>

    <section class="section-card">
      <h2>主题与换肤</h2>
      <p>内置经典/提案两套预设 + 十二节气 × 明暗共 <strong>24 套主题组合</strong>（<code>kit::season</code>）。</p>
      <p>所有颜色、圆角、尺寸集中在设计令牌里，换肤只改一处，组件代码零改动：</p>
      <pre><code>pub const ACCENT: Color32 = Color32::from_rgb(0x4C, 0x9A, 0xF3);
pub const RADIUS: u8 = 5;
pub const BTN_H: f32 = 30.0;</code></pre>
      <p>运行时换肤：<code>Tokens::store(ctx)</code> 即时生效，支持全局过渡动画。</p>
    </section>

    <section class="section-card">
      <h2>内嵌字体</h2>
      <p>组件库内嵌了 <strong>HarmonyOS Sans SC</strong>（鸿蒙字体）的 Regular / Medium / Bold 三字重，可在应用启动时安装：</p>
      <pre><code>kit::fonts::install_embedded(&cc.egui_ctx, EmbeddedFonts { ... });</code></pre>
      <p>安装时会按「内嵌字体 → 磁盘字体 → 系统字体」三级回退，不会因为字体缺失出问题。</p>
      <p class="tip">
        ⚠️ HarmonyOS Sans SC 有独立的字体许可协议（非 MIT），商用前请自行评估合规风险。
      </p>
    </section>
  </ProjectDetail>
</template>

<style lang="less" scoped>
.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 12px;
  margin-top: 8px;
}

.feature-group {
  padding: 12px 14px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);

  h4 {
    font-size: 13px;
    color: var(--primary);
    margin: 0 0 8px 0;
    font-weight: 600;
  }

  p {
    margin: 0;
    font-size: 12px;
    color: var(--text-dim);
    line-height: 1.6;
  }
}

.tip {
  margin-top: 12px;
  padding: 12px 16px;
  background: rgba(210, 153, 34, 0.1);
  border: 1px solid rgba(210, 153, 34, 0.3);
  border-radius: var(--radius-sm);
  color: var(--warning);
  font-size: 13px;
}
</style>
