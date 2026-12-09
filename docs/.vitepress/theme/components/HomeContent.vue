<script setup>
import { computed } from 'vue'
import { withBase } from 'vitepress'
import { projects } from '../data/site.js'
import { uiState, matchType } from '../data/ui-state.js'

const href = id => withBase('/projects/' + id + '/')

// 分类状态来自顶栏（ui-state 共享），切到详情页再点分类会跳回首页
const visible = computed(() => projects.filter(p => matchType(p, uiState.filter)))

// 统计数字全部由数据源派生，补零对齐效果图的 08 / 06 / 08
const pad = n => String(n).padStart(2, '0')
const stats = computed(() => [
  { label: '收录项目', value: pad(projects.length) },
  { label: '应用类型', value: pad(new Set(projects.map(p => p.type)).size) },
  { label: '开源项目', value: pad(projects.filter(p => p.github).length) }
])

// 版本一览：按项目原始顺序，空版本显示为 —
const versionList = computed(() => projects.map(p => ({
  name: p.name,
  fullName: p.fullName,
  version: p.version || '—',
  hasVersion: !!p.version,
  href: href(p.id)
})))
</script>

<template>
  <div class="home-page">
   <div class="bento-wrap">
    <!-- 第 1 屏：Hero -->
    <section class="snap-screen screen-hero">
      <header class="hero fade-up">
        <h1 class="hero-title">做过的东西，<span>都在这里</span></h1>
        <p class="hero-sub">
          桌面应用、Web 服务、移动端与命令行工具。点开任意一张卡片，查看功能说明与使用指南。
        </p>
        <div class="facts">
          <div v-for="s in stats" :key="s.label" class="fact">
            <div class="fact-n">{{ s.value }}</div>
            <div class="fact-l">{{ s.label }}</div>
          </div>
        </div>
      </header>
    </section>

    <!-- 第 2 屏：项目 Bento 网格（分类筛选已移至顶栏） -->
    <section class="snap-screen screen-projects">
      <div class="sec-head fade-up">
        <h2>全部项目</h2>
        <span>按类型排列 · {{ visible.length }} 个</span>
      </div>
      <div class="bento">
      <a
        v-for="(p, idx) in visible"
        :key="p.id"
        class="tile fade-up"
        :class="{
          wide: (uiState.filter === 'all' && p.id === 'qsm') || (uiState.filter !== 'all' && idx === 0),
          feature: uiState.filter === 'all' && p.id === 'qsm'
        }"
        :href="href(p.id)"
      >
        <span class="ver">{{ p.version || '—' }}</span>
        <span class="badge" :style="{ background: p.accent + '24' }">
          <ProjectIcon :icon="p.icon" :size="24" />
        </span>
        <h3>{{ p.name }}</h3>
        <div class="full">{{ p.fullName }}</div>
        <p>{{ p.desc }}</p>
        <div class="tags">
          <span v-for="t in p.tags" :key="t">{{ t }}</span>
        </div>
        <span class="arrow">{{ uiState.filter === 'all' && p.id === 'qsm' ? '↗' : '→' }}</span>
      </a>
      </div>
    </section>

    <!-- 第 3 屏：版本一览 -->
    <section class="snap-screen screen-versions">
      <div class="sec-head fade-up">
        <h2>版本一览</h2>
        <span>数据来自 site.js</span>
      </div>
      <div class="version-card fade-up">
        <div class="vgrid">
          <a
            v-for="v in versionList"
            :key="v.name"
            class="vrow"
            :href="v.href"
          >
            <span class="n">{{ v.name }}</span>
            <span class="v" :class="{ empty: !v.hasVersion }">{{ v.version }}</span>
          </a>
        </div>
      </div>
    </section>
   </div>
  </div>
</template>

<style scoped>
/* Bento 专用变量：浅色 1:1 还原效果图，深色做对应拼贴（站点默认深色） */
:global(html) {
  --bento-card: #14191f;
  --bento-ink: #e9eef3;
  --bento-ink-soft: #8b959f;
  --bento-ink-mute: #626d78;
  --bento-line: rgba(255, 255, 255, 0.08);
  --bento-chip: rgba(255, 255, 255, 0.06);
  --bento-accent: #22d3ee;
  --bento-accent-soft: rgba(34, 211, 238, 0.1);
  --bento-shadow: 0 1px 2px rgba(0, 0, 0, 0.2), 0 8px 28px rgba(0, 0, 0, 0.32);
  --bento-shadow-hover: 0 2px 6px rgba(0, 0, 0, 0.25), 0 16px 44px rgba(0, 0, 0, 0.45);
  --bento-feature: linear-gradient(135deg, #121820, #1d2630);
}
:global(html[data-theme="light"]) {
  --bento-card: #ffffff;
  --bento-ink: #1d1d1f;
  --bento-ink-soft: #6e6e73;
  --bento-ink-mute: #a1a1a6;
  --bento-line: rgba(0, 0, 0, 0.06);
  --bento-chip: rgba(0, 0, 0, 0.04);
  --bento-accent: #0071e3;
  --bento-accent-soft: rgba(0, 113, 227, 0.08);
  --bento-shadow: 0 1px 2px rgba(0, 0, 0, 0.04), 0 8px 24px rgba(0, 0, 0, 0.05);
  --bento-shadow-hover: 0 2px 4px rgba(0, 0, 0, 0.05), 0 16px 40px rgba(0, 0, 0, 0.1);
  --bento-feature: linear-gradient(135deg, #1d1d1f, #2c2c2e);
}

/* —— 全屏吸附滚动：仅首页生效（home-bento class 来自 index.md frontmatter）——
   html 是滚动容器；每屏 100vh，scroll-snap-stop 保证一次滚轮只翻一屏。
   顶栏 fixed 占 64px，由各屏 padding-top 补偿，内容在剩余空间垂直居中。 */
:global(html:has(.Layout.home-bento)) {
  scroll-snap-type: y mandatory;
}
.home-page {
  padding-top: 0;
}
.snap-screen {
  height: 100vh;
  min-height: 100vh;
  box-sizing: border-box;
  padding-top: var(--vp-nav-height, 64px);
  scroll-snap-align: start;
  scroll-snap-stop: always;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
/* 居中容器：VitePress 文档层宽度限制已由 style.css 的 home-bento 规则解除，
   这里接管 1120px 最大宽度与左右留白（与效果图一致） */
.bento-wrap {
  max-width: 1120px;
  margin: 0 auto;
  padding: 0 32px;
}

/* —— Hero —— */
.hero {
  text-align: center;
  /* snap-screen 已做垂直居中 + 顶栏补偿，这里不再叠加顶部大留白 */
  padding: 0;
}
.hero-title {
  font-size: clamp(38px, 6.5vw, 60px);
  font-weight: 700;
  letter-spacing: -0.045em;
  line-height: 1.1;
  margin: 0 0 18px;
  border: none;
  padding: 0;
  color: var(--bento-ink);
}
.hero-title span { color: var(--bento-accent); }
.hero-sub {
  font-size: 15px;
  color: var(--bento-ink-soft);
  line-height: 1.7;
  max-width: 540px;
  margin: 0 auto;
}
.facts {
  display: flex;
  justify-content: center;
  gap: 14px;
  margin-top: 34px;
  flex-wrap: wrap;
}
.fact {
  background: var(--bento-card);
  border: 1px solid var(--bento-line);
  border-radius: 12px;
  padding: 14px 24px;
  min-width: 116px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
}
.fact-n {
  font-size: 24px;
  font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--bento-ink);
  line-height: 1;
}
.fact-l {
  font-size: 11.5px;
  color: var(--bento-ink-mute);
  margin-top: 6px;
}

/* —— 区块标题 —— */
.sec-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin: 44px 0 18px;
}
.sec-head h2 {
  font-size: 19px;
  font-weight: 600;
  letter-spacing: -0.02em;
  margin: 0;
  padding: 0;
  border: none;
  color: var(--bento-ink);
}
.sec-head span {
  font-size: 12px;
  color: var(--bento-ink-mute);
}

/* —— Bento 网格 —— */
.bento {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
}
.tile {
  background: var(--bento-card);
  border: 1px solid var(--bento-line);
  border-radius: 22px;
  padding: 24px;
  text-decoration: none;
  color: var(--bento-ink);
  box-shadow: var(--bento-shadow);
  transition: all 0.28s cubic-bezier(0.2, 0, 0, 1);
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-height: 212px;
}
.tile:hover {
  transform: translateY(-4px) scale(1.01);
  box-shadow: var(--bento-shadow-hover);
}
.tile.wide { grid-column: span 2; }
.tile .badge {
  width: 48px;
  height: 48px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: auto;
}
.tile h3 {
  font-size: 18px;
  font-weight: 600;
  letter-spacing: -0.02em;
  margin: 20px 0 0;
  color: var(--bento-ink);
}
.tile .full {
  font-size: 12.5px;
  color: var(--bento-ink-mute);
  margin-top: 3px;
}
.tile p {
  font-size: 13px;
  color: var(--bento-ink-soft);
  line-height: 1.55;
  margin: 10px 0 0;
}
.tile .tags {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 14px;
}
.tile .tags span {
  font-size: 10.5px;
  color: var(--bento-ink-soft);
  background: var(--bento-chip);
  padding: 4px 9px;
  border-radius: 8px;
}
.tile .ver {
  position: absolute;
  top: 22px;
  right: 22px;
  font-size: 11px;
  font-weight: 600;
  color: var(--bento-ink-mute);
}
.tile .arrow {
  position: absolute;
  bottom: 22px;
  right: 22px;
  font-size: 16px;
  color: var(--bento-ink-mute);
  transition: transform 0.25s;
}
.tile:hover .arrow { transform: translateX(3px); color: var(--bento-accent); }

/* 主推卡：两种主题下都是深色拼贴 */
.tile.feature {
  background: var(--bento-feature);
  color: #fff;
  border: none;
}
.tile.feature h3 { color: #fff; }
.tile.feature .full,
.tile.feature p { color: rgba(255, 255, 255, 0.62); }
.tile.feature .badge { background: rgba(255, 255, 255, 0.14); }
.tile.feature .ver { color: rgba(255, 255, 255, 0.5); }
.tile.feature .tags span { background: rgba(255, 255, 255, 0.12); color: rgba(255, 255, 255, 0.8); }
.tile.feature:hover .arrow { transform: translate(3px, -3px); color: #fff; }

/* —— 版本一览 —— */
.version-card {
  background: var(--bento-card);
  border: 1px solid var(--bento-line);
  border-radius: 22px;
  padding: 26px 28px;
  box-shadow: var(--bento-shadow);
}
.vgrid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 10px 24px;
}
.vrow {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid var(--bento-line);
  font-size: 12.5px;
  color: inherit;
  text-decoration: none;
  transition: color 0.18s;
}
.vrow:hover .n { color: var(--bento-accent); }
.vrow .n { color: var(--bento-ink-soft); }
.vrow .v { font-weight: 600; color: var(--bento-accent); }
.vrow .v.empty { color: var(--bento-ink-mute); }

/* —— 入场动画：SSR 首屏即显示，不依赖 JS —— */
.fade-up { animation: home-fade-up 0.5s ease both; }
@keyframes home-fade-up {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@media (max-width: 900px) {
  .bento { grid-template-columns: repeat(2, 1fr); }
  .tile.wide { grid-column: span 2; }
}
@media (max-width: 560px) {
  .bento-wrap { padding: 0 18px; }
  .hero { padding: 36px 0 0; }
  .bento { grid-template-columns: 1fr; }
  .tile.wide { grid-column: span 1; }
  .sec-head { margin: 36px 0 16px; }
}

/* 矮屏 / 窄屏降级：内容会超出一屏，mandatory 吸附会卡住溢出内容，
   故关掉吸附、恢复自然文档流（高度由内容撑开） */
@media (max-width: 960px), (max-height: 720px) {
  :global(html:has(.Layout.home-bento)) { scroll-snap-type: none; }
  .snap-screen {
    height: auto;
    min-height: 100vh;
    scroll-snap-align: none;
    scroll-snap-stop: normal;
  }
  /* 项目屏内部需自然滚动时，sec-head 留白收紧 */
  .screen-projects .sec-head { margin-top: 0; }
}
</style>
