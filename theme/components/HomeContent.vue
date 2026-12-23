<script setup>
import { computed, ref, onBeforeUnmount } from 'vue'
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

// 右侧竖排诗词：4 句各一列（每句 14 字含中间空格断句），从右往左逐列显现
const verseLines = [
  '终是烟酒入了胃 一半清醒一半醉',
  '一烟一酒一段情 半生回忆半生行',
  '香烟到头都是灰 烈酒到头终是泪',
  '红尘来去皆无痕 抽烟喝酒忘故人'
]

// 右侧图标无规则散点：位置(x/y 为容器左上角百分比)与漂浮节奏各自不同
const scatter = [
  { x: 4, y: 8, d: 0 },
  { x: 38, y: 0, d: 0.7 },
  { x: 72, y: 14, d: 1.4 },
  { x: 16, y: 40, d: 0.35 },
  { x: 54, y: 34, d: 1.05 },
  { x: 84, y: 48, d: 1.75 },
  { x: 6, y: 68, d: 0.55 },
  { x: 46, y: 74, d: 1.25 }
]

// 项目数可能超过手绘坐标数：新增项目从网格里挑「离已用点最远」的空位，
// 避免取模复用同一坐标导致图标完全重叠。
const scatterPoints = (() => {
  const pts = scatter.slice(0, Math.min(projects.length, scatter.length)).map(p => ({ ...p }))
  while (pts.length < projects.length) {
    let best = null
    let bestDist = -1
    for (let x = 8; x <= 88; x += 8) {
      for (let y = 6; y <= 86; y += 8) {
        const dist = Math.min(...pts.map(p => Math.hypot(x - p.x, y - p.y)))
        if (dist > bestDist) { bestDist = dist; best = { x, y } }
      }
    }
    if (!best) break
    pts.push({ ...best, d: ((pts.length * 7) % 15) / 10 })
  }
  return pts
})()

// —— 磁吸跟随：鼠标靠近时图标被轻微吸引，离开归位 ——
// 用 rAF 节流，只在坐标变化时写 CSS 变量；触屏与「减少动态」下不启用。
const waveGrid = ref(null)
const canMagnet = typeof window !== 'undefined'
  && window.matchMedia('(hover: hover) and (pointer: fine)').matches
  && !window.matchMedia('(prefers-reduced-motion: reduce)').matches
let waveFrame = 0
function onWaveMove(e) {
  if (!canMagnet || !waveGrid.value) return
  const { clientX: mx, clientY: my } = e
  cancelAnimationFrame(waveFrame)
  waveFrame = requestAnimationFrame(() => {
    waveGrid.value?.querySelectorAll('.wave-cell').forEach(cell => {
      const r = cell.getBoundingClientRect()
      const dx = r.left + r.width / 2 - mx
      const dy = r.top + r.height / 2 - my
      const dist = Math.hypot(dx, dy) || 1
      const pull = Math.max(0, 1 - dist / 180) * 14
      cell.style.setProperty('--mx', (-dx / dist * pull).toFixed(2) + 'px')
      cell.style.setProperty('--my', (-dy / dist * pull).toFixed(2) + 'px')
    })
  })
}
function onWaveLeave() {
  cancelAnimationFrame(waveFrame)
  waveGrid.value?.querySelectorAll('.wave-cell').forEach(cell => {
    cell.style.setProperty('--mx', '0px')
    cell.style.setProperty('--my', '0px')
  })
}
onBeforeUnmount(() => cancelAnimationFrame(waveFrame))
</script>

<template>
  <div class="home-page">
   <div class="bento-wrap">
    <!-- 第 1 屏：Hero（左文案 + 右 4×2 波浪图标阵列） -->
    <section class="snap-screen screen-hero">
      <!-- 背景对射（贯穿 A · 画外穿入）：独立背景层，明确压在 Hero 文案与散点图标之下 -->
      <div class="wave-crossfire" aria-hidden="true">
          <span class="cf-axis"></span>
          <span class="cf-rail"></span>
          <span class="cf-core"></span>
          <span class="cf-flash"></span>
          <span class="cf-slash"></span>
          <span class="cf-shock"></span>
          <span class="cf-wave w1"></span>
          <span class="cf-wave w2"></span>
          <span class="cf-wave w3"></span>
          <span class="cf-wave w4"></span>
          <span class="cf-spark s1"></span>
          <span class="cf-spark s2"></span>
          <span class="cf-spark s3"></span>
          <span class="cf-spark s4"></span>
          <span class="cf-spark s5"></span>
          <span class="cf-spark s6"></span>
          <span class="cf-spark s7"></span>
          <span class="cf-spark s8"></span>
          <span class="cf-beam l"></span>
          <span class="cf-beam r"></span>
          <span class="cf-head l"></span>
          <span class="cf-head r"></span>
          <span class="cf-head l d2"></span>
          <span class="cf-head r d2"></span>
          <span class="cf-dot"></span>
          <span class="cf-dot l"></span>
          <span class="cf-dot sub u1"></span>
          <span class="cf-dot sub u2 l"></span>
          <span class="cf-dot sub d1"></span>
          <span class="cf-dot sub d2 l"></span>
      </div>
      <header class="hero fade-up">
        <div class="hero-copy">
          <h1 class="hero-title">世界的尽头<span>就是没有尽头</span></h1>
          <p class="hero-sub">
            桌面应用、Web 服务、移动端与命令行工具。点开任意一张卡片，查看功能说明与使用指南。
          </p>
          <div class="facts">
            <div v-for="s in stats" :key="s.label" class="fact">
              <div class="fact-n">{{ s.value }}</div>
              <div class="fact-l">{{ s.label }}</div>
            </div>
          </div>
        </div>

        <!-- 无规则散点：图标错落漂浮，点击进项目详情 -->
        <div
          ref="waveGrid"
          class="wave-grid"
          aria-label="项目图标"
          @mousemove="onWaveMove"
          @mouseleave="onWaveLeave"
        >
          <a
            v-for="(p, i) in projects"
            :key="p.id"
            class="wave-cell"
            :href="href(p.id)"
            :title="p.detailTitle || p.name"
            :style="{ left: scatterPoints[i].x + '%', top: scatterPoints[i].y + '%', '--d': scatterPoints[i].d + 's', '--wave-c': p.accent }"
          >
            <span class="wave-inner">
              <span class="wave-orbit"></span>
              <span class="wave-ripple"></span>
              <span class="wave-track"></span>
              <span class="wave-sweep"></span>
              <span class="wave-nodes"></span>
              <ProjectIcon :icon="p.icon" :size="28" />
            </span>
          </a>
        </div>

        <!-- 竖排草书诗词：右侧叠加层；逐字书写，从右往左逐列写完；轻量无框 -->
        <div class="hero-verse" aria-label="烟酒诗词">
          <span
            v-for="(line, i) in verseLines"
            :key="i"
            class="verse-col"
            :style="{ '--col': i }"
          >{{ line }}</span>
        </div>
      </header>
    </section>

    <!-- 第 2 屏：项目 Bento 网格（分类筛选已移至顶栏） -->
    <section id="screen-projects" class="snap-screen screen-projects">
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
        <span class="badge" :style="{ '--badge-accent': p.accent }">
          <ProjectIcon :icon="p.icon" :size="32" />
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
   </div>
  </div>
</template>

<style scoped lang="scss">
/* Bento 主题变量映射：两套配色抽为 map + @each，消除逐条赋值 */
$bento-dark: (
  card: var(--bento-card-dark),
  ink: var(--bento-ink-dark),
  ink-soft: var(--bento-ink-soft-dark),
  ink-mute: var(--bento-ink-mute-dark),
  line: var(--bento-line-dark),
  chip: var(--bento-chip-dark),
  accent: var(--accent-fixed),
  accent-soft: var(--bento-accent-soft-dark),
  shadow: var(--bento-shadow-dark),
  shadow-hover: var(--bento-shadow-dark-hover)
);
$bento-light: (
  card: var(--bento-card-light),
  ink: var(--bento-ink-light),
  ink-soft: var(--bento-ink-soft-light),
  ink-mute: var(--bento-ink-mute-light),
  line: var(--bento-line-light),
  chip: var(--bento-chip-light),
  accent: var(--bento-accent-light),
  accent-soft: var(--bento-accent-soft-light),
  shadow: var(--bento-shadow-light),
  shadow-hover: var(--bento-shadow-light-hover)
);
/* 暖色护眼：米黄底必须配深色文字；沿用主题已有语义色 token，避免与全局配色脱节 */
$bento-warm: (
  card: var(--bento-card-light),
  ink: #3a3226,
  ink-soft: #544b3c,
  ink-mute: #6d6250,
  line: rgba(58, 50, 38, 0.10),
  chip: rgba(58, 50, 38, 0.06),
  accent: var(--accent),
  accent-soft: rgba(152, 79, 12, 0.08),
  shadow: var(--bento-shadow-light),
  shadow-hover: var(--bento-shadow-light-hover)
);

@mixin bento-vars($map) {
  @each $key, $val in $map {
    --bento-#{$key}: #{$val};
  }
}

/* Bento 专用变量：浅色 1:1 还原效果图，深色做对应拼贴（站点默认深色）；暖色护眼单独映射 */
:global(html) {
  @include bento-vars($bento-dark);
  --bento-feature: linear-gradient(135deg, var(--bento-feature-dark-1), var(--bento-feature-dark-2));
  /* 诗词雕刻：淡度做在文字色 alpha 里（阴影独立显现，不被整体 opacity 淡化）。
     阴刻加深 = B 双边凹陷（上暗下亮）+ D 柔光加深暗边；浅色/暖色底反向适配 */
  --verse-ink: rgba(170, 182, 194, 0.21);
  --verse-shadow: 0 -1px 1px rgba(0, 0, 0, 0.85), 0 1px 0 rgba(255, 255, 255, 0.18), 0 0 2px rgba(160, 180, 200, 0.14);
}
:global(html[data-theme="light"]) {
  @include bento-vars($bento-light);
  --bento-feature: linear-gradient(135deg, var(--bento-feature-light-1), var(--bento-feature-light-2));
  --verse-ink: rgba(110, 110, 115, 0.22);
  --verse-shadow: 0 -1px 1px rgba(0, 0, 0, 0.32), 0 1px 0 rgba(255, 255, 255, 0.9), 0 0 2px rgba(0, 0, 0, 0.06);
}
:global(html[data-theme="warm"]) {
  @include bento-vars($bento-warm);
  --bento-feature: linear-gradient(135deg, var(--bento-feature-light-1), var(--bento-feature-light-2));
  --verse-ink: rgba(84, 75, 60, 0.22);
  --verse-shadow: 0 -1px 1px rgba(60, 45, 25, 0.34), 0 1px 0 rgba(255, 252, 240, 0.9), 0 0 2px rgba(90, 70, 45, 0.08);
}

/* —— 全屏吸附滚动：仅首页生效（home-bento class 来自 index.md frontmatter）——
   html 是滚动容器；每屏 100vh，scroll-snap-stop 保证一次滚轮只翻一屏。
   顶栏 fixed 占 64px，由各屏 padding-top 补偿，内容在剩余空间垂直居中。 */
:global(html:has(.Layout.home-bento)) {
  scroll-snap-type: y mandatory;
}
.home-page {
  padding-top: 0;
  overflow-x: clip; /* 全屏对射层 100vw 不产生横向滚动条 */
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

.screen-hero {
  position: relative; /* 为独立背景对射层提供定位基准 */
}
/* —— Hero：左文案 + 右波浪图标阵列（原始两列布局，诗词为绝对定位叠加层）—— */
.hero {
  position: relative;
  z-index: 1; /* 前景：文案、散点图标、诗词整体浮在背景对射层之上 */
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(0, 0.85fr);
  align-items: center;
  gap: var(--sp-40);
  text-align: left;
  /* snap-screen 已做垂直居中 + 顶栏补偿，这里不再叠加顶部大留白 */
  padding: 0;
}
.hero-copy {
  position: relative;
  z-index: 1; /* 浮在诗词背景幕之上 */
  min-width: 0;
}
.hero-title {
  font-size: clamp(34px, 4.5vw, 52px);
  font-weight: 700;
  letter-spacing: -0.045em;
  line-height: 1.12;
  margin: 0 0 18px;
  border: none;
  padding: 0;
  color: var(--bento-ink);
  white-space: nowrap;
  /* 打字机：11 汉字逐字显现 → 停留 → 逐字擦除 → 空白，9s 循环；右边框作光标。文字完整在 DOM 中 */
  width: 10.5em;
  max-width: 100%;
  overflow: hidden;
  border-right: 2px solid var(--bento-accent);
  animation: hero-type 9s linear 0.25s infinite, hero-caret 0.7s step-end infinite;

  span {
    color: var(--bento-accent);
  }
}
@keyframes hero-type {
  /* 每段的 timing-function 写在起点关键帧上：0~27% 打字、27~70% 停留、70~92% 擦除、92~100% 空白 */
  0% { width: 0; animation-timing-function: steps(11, end); }
  27% { width: 10.5em; animation-timing-function: linear; }
  70% { width: 10.5em; animation-timing-function: steps(11, end); }
  92%, 100% { width: 0; }
}
@keyframes hero-caret {
  0%, 49% { border-right-color: var(--bento-accent); }
  50%, 100% { border-right-color: transparent; }
}
.hero-sub {
  font-size: var(--fs-lg);
  color: var(--bento-ink-soft);
  line-height: 1.7;
  max-width: 520px;
  margin: 0;
}
.facts {
  display: flex;
  justify-content: flex-start;
  gap: var(--sp-14);
  margin-top: 34px;
  flex-wrap: wrap;
}

/* —— 竖排草书诗词：绝对定位叠加在最右留白，不占用 Hero 两列布局 ——
   逐字书写：每个字沿竖排方向由上至下用 clip-path 展开，模拟落笔；列间错峰、字间递进 */
@font-face {
  font-family: 'VerseCalligraphy';
  src: url('../fonts/verse-calligraphy.woff2') format('woff2');
  font-style: normal;
  font-weight: 400;
  font-display: swap;
}
.hero-verse {
  /* 方案B：诗词放大铺满右半作背景幕，文案与图标浮在其上 */
  position: absolute;
  top: 50%;
  right: 0;
  /* 宽度由 4 列内容撑开；右推到视口右侧但留 32px 安全边，字号放大后避免最右列被裁 */
  width: max-content;
  transform: translate(calc((100vw - 1120px) / 2 - 32px), -50%);
  z-index: 0;
  /* 默认隐藏，仅 PC（宽屏 + 精确指针/鼠标）下由下方媒体查询开启；手机、平板一律不显示 */
  display: none;
  /* 第一句在最右，按传统竖排从右往左读 */
  flex-direction: row-reverse;
  /* 列距缩小一半：4 列更集中成一组淡幕；宽度由内容撑开，gap 即实际间距 */
  gap: clamp(12px, 1.8vw, 32px);
  align-items: center;
  pointer-events: none;
}
.verse-col {
  /* 竖排写在列上（不能写父容器，否则 flex row 变垂直方向导致各列堆叠） */
  writing-mode: vertical-rl;
  font-family: 'VerseCalligraphy', 'STKaiti', 'KaiTi', cursive;
  /* 背景幕字号：回升到约 48px，让草书笔意可辨，透明度仍低保持影子感 */
  font-size: clamp(34px, 2.5vw, 48px);
  line-height: 1.32;
  letter-spacing: 0.04em;
  /* 雕刻阴刻：文字色带 alpha（淡度）+ 阴影独立显现凹陷质感 */
  color: var(--verse-ink);
  text-shadow: var(--verse-shadow);
  white-space: nowrap;
  /* 整列一次连贯写出：clip-path 从上往下平滑扫开（非逐字）。
     4 列严格串行——每列写完（1.6s）才轮到下一列：延迟 = 列序 * (时长 + 0.1s 间隔) */
  clip-path: inset(0 0 100% 0);
  animation: verse-write 1.6s cubic-bezier(0.33, 0.1, 0.35, 1) forwards;
  animation-delay: calc(var(--col) * 1.7s + 0.3s);
}
@keyframes verse-write {
  /* 书写淡入：淡度由文字色 alpha 决定（见 --verse-ink），opacity 只做写入淡入 */
  from { clip-path: inset(0 0 100% 0); opacity: 0; }
  to { clip-path: inset(0 0 0 0); opacity: 1; }
}

/* —— 无规则散点图标：错落漂浮，位置与节奏各自不同 —— */
.wave-grid {
  position: relative;
  z-index: 1; /* 浮在诗词背景幕之上 */
  width: 100%;
  max-width: 420px;
  height: 340px;
  justify-self: end;
}
/* —— 背景对射（贯穿 A · 画外穿入）：01 双束激光 + 04 双向粒子，从屏外一直射入、在散点区中心撞击并穿出 ——
   对射层脱离 1120px 内容容器，100vw 铺满整屏；--over 为左右越界量（50% ≈ 720px），
   让渐隐全部落在屏幕外很远的位置，屏幕边缘处光束仍是匀速穿行的亮线而非收尾淡出；
   --mid 由 Hero 两列栅格反推散点区中心在视口中的位置 */
.wave-crossfire {
  --cf-t: 5.2s; /* 放慢整体节奏，撞击与水波更从容 */
  --over: 50%; /* 光束越界量 */
  --over-dot: 24%; /* 粒子越界量：保证从屏外飞入，又不至于速度过快 */
  --hero-w: min(1056px, calc(100vw - 64px));
  --mid: calc(50% + var(--hero-w) / 2 - min(210px, (var(--hero-w) - 40px) * 0.85 / 4.4));
  /* 冲击线走屏幕中部：落在副标题与统计块之间的留白，撞点正对图标群中心 */
  --cy: calc(var(--vp-nav-height, 64px) + (100% - var(--vp-nav-height, 64px)) / 2 + 20px);
  position: absolute;
  top: 0;
  left: 50%;
  width: 100vw;
  height: 100%;
  transform: translateX(-50%);
  z-index: 0;
  opacity: 0.8; /* 线已避开图标，保持可见贯穿但仍在前景内容之后 */
  overflow: hidden;
  pointer-events: none;
}
.wave-crossfire > span {
  position: absolute;
  display: block;
  pointer-events: none;
  z-index: 1; /* 基准：光核、水波、基准线都在下层 */
}
/* 隐藏贯穿水平线（基准线 / 激光载体 / 推进亮头），只留撞击、水波与粒子对射 */
.wave-crossfire .cf-axis,
.wave-crossfire .cf-rail,
.wave-crossfire .cf-beam,
.wave-crossfire .cf-head { display: none; }
/* 基准线满铺整个视口且不在屏边渐隐，视觉上无限延伸出画外 */
.wave-crossfire .cf-axis,
.wave-crossfire .cf-rail {
  left: 0;
  right: 0;
  top: var(--cy);
  height: 1px;
  background: linear-gradient(90deg, color-mix(in srgb, var(--accent) 18%, transparent), color-mix(in srgb, var(--accent) 20%, transparent) 50%, color-mix(in srgb, var(--accent) 18%, transparent));
}
/* 激光在水波与光核之上，确保线头清晰打到撞点不被光雾吞掉；保持常亮载体，任意时刻均贯穿屏外 */
.wave-crossfire .cf-beam {
  top: var(--cy);
  height: 1.5px;
  margin-top: -0.75px;
  z-index: 3;
  animation: wave-cf-beam var(--cf-t) cubic-bezier(0.35, 0, 0.25, 1) infinite;
}
.wave-crossfire .cf-beam.l {
  left: calc(0% - var(--over));
  width: calc(var(--mid) + var(--over));
  transform-origin: left center;
  /* 屏幕边缘落在渐变 ~40% 处，此处已有 52% 亮度，一路到撞点提亮为白热线头，衰减全在屏外 */
  background: linear-gradient(90deg, transparent 0%, color-mix(in srgb, var(--accent) 52%, transparent) 40%, color-mix(in srgb, var(--accent) 68%, transparent) 72%, color-mix(in srgb, var(--accent) 45%, white) 100%);
  box-shadow: 0 0 8px color-mix(in srgb, var(--accent) 26%, transparent);
}
.wave-crossfire .cf-beam.r {
  right: calc(0% - var(--over));
  width: calc(100% - var(--mid) + var(--over));
  transform-origin: right center;
  background: linear-gradient(270deg, transparent 0%, color-mix(in srgb, var(--accent) 52%, transparent) 40%, color-mix(in srgb, var(--accent) 68%, transparent) 72%, color-mix(in srgb, var(--accent) 45%, white) 100%);
  box-shadow: 0 0 8px color-mix(in srgb, var(--accent) 26%, transparent);
}
/* 推进亮头 + 拖尾：从屏外冲入、46% 在撞点顿挫，再穿过彼此冲出对侧屏外 */
.wave-crossfire .cf-head {
  --head-w: 420px;
  top: var(--cy);
  width: var(--head-w);
  height: 3px;
  margin-top: -1.5px;
  z-index: 3;
  border-radius: var(--radius-full);
  box-shadow: 0 0 16px 2px color-mix(in srgb, var(--accent) 55%, transparent);
  animation: wave-cf-head-r var(--cf-t) cubic-bezier(0.35, 0, 0.25, 1) infinite;
}
.wave-crossfire .cf-head::after {
  content: '';
  position: absolute;
  top: 50%;
  width: 8px;
  height: 8px;
  margin-top: -4px;
  border-radius: var(--radius-full);
  background: radial-gradient(circle, white, color-mix(in srgb, var(--accent) 70%, white) 55%, transparent 100%);
  box-shadow: 0 0 14px 3px color-mix(in srgb, var(--accent) 75%, transparent);
}
.wave-crossfire .cf-head.l {
  background: linear-gradient(90deg, transparent, color-mix(in srgb, var(--accent) 30%, transparent) 35%, color-mix(in srgb, var(--accent) 75%, transparent) 82%, color-mix(in srgb, var(--accent) 60%, white) 100%);
}
.wave-crossfire .cf-head.l::after { right: -4px; }
.wave-crossfire .cf-head.r {
  background: linear-gradient(270deg, transparent, color-mix(in srgb, var(--accent) 30%, transparent) 35%, color-mix(in srgb, var(--accent) 75%, transparent) 82%, color-mix(in srgb, var(--accent) 60%, white) 100%);
  animation-name: wave-cf-head-l;
}
.wave-crossfire .cf-head.r::after { left: -4px; }
/* 错峰半周期的接力亮头：主组进入空窗时由 d2 组继续从屏外推进，杜绝整条线「消失」 */
.wave-crossfire .cf-head.d2 {
  animation-delay: calc(var(--cf-t) * -0.5);
  filter: opacity(0.7);
  height: 2px;
  margin-top: -1px;
  box-shadow: 0 0 10px 1px color-mix(in srgb, var(--accent) 38%, transparent);
}
.wave-crossfire .cf-head.d2::after { width: 6px; height: 6px; margin-top: -3px; }
.wave-crossfire .cf-core {
  left: var(--mid);
  top: var(--cy);
  width: 104px;
  height: 104px;
  margin: -52px 0 0 -52px;
  background: radial-gradient(circle, color-mix(in srgb, var(--accent) 16%, transparent) 0%, color-mix(in srgb, var(--accent) 4%, transparent) 40%, transparent 70%);
  animation: wave-cf-core var(--cf-t) ease-out infinite;
}
/* —— 撞击瞬间：白热爆闪 + 垂直冲击缝 + 主冲击环 + 8 向放射火花 —— */
.wave-crossfire .cf-flash {
  left: var(--mid);
  top: var(--cy);
  width: 68px;
  height: 68px;
  margin: -34px 0 0 -34px;
  border-radius: var(--radius-full);
  background: radial-gradient(circle, white 0%, color-mix(in srgb, var(--accent) 35%, white) 22%, color-mix(in srgb, var(--accent) 45%, transparent) 55%, transparent 78%);
  animation: wave-cf-flash var(--cf-t) ease-out infinite;
}
.wave-crossfire .cf-slash {
  left: var(--mid);
  top: var(--cy);
  width: 1.5px;
  height: 96px;
  margin: -48px 0 0 -0.75px;
  z-index: 4;
  background: linear-gradient(180deg, transparent, color-mix(in srgb, var(--accent) 70%, white) 50%, transparent);
  box-shadow: 0 0 10px 1px color-mix(in srgb, var(--accent) 42%, transparent);
  animation: wave-cf-slash var(--cf-t) ease-out infinite;
}
.wave-crossfire .cf-shock {
  left: var(--mid);
  top: var(--cy);
  width: 40px;
  height: 40px;
  margin: -20px 0 0 -20px;
  border-radius: var(--radius-full);
  border: 1.5px solid color-mix(in srgb, var(--accent) 62%, white);
  box-shadow: 0 0 12px color-mix(in srgb, var(--accent) 24%, transparent);
  animation: wave-cf-shock var(--cf-t) ease-out infinite;
}
.wave-crossfire .cf-spark {
  left: var(--mid);
  top: var(--cy);
  width: 44px;
  height: 1.5px;
  margin-top: -0.75px;
  z-index: 2;
  transform-origin: 0 50%;
  background: linear-gradient(90deg, color-mix(in srgb, var(--accent) 90%, white), transparent);
  box-shadow: 0 0 8px color-mix(in srgb, var(--accent) 65%, transparent);
  animation: wave-cf-spark var(--cf-t) ease-out infinite;
}
.wave-crossfire .cf-spark.s1 { --ang: 0deg; --len: 1.25; }
.wave-crossfire .cf-spark.s2 { --ang: 45deg; --len: 0.9; }
.wave-crossfire .cf-spark.s3 { --ang: 90deg; --len: 1.1; }
.wave-crossfire .cf-spark.s4 { --ang: 135deg; --len: 0.85; }
.wave-crossfire .cf-spark.s5 { --ang: 180deg; --len: 1.25; }
.wave-crossfire .cf-spark.s6 { --ang: 225deg; --len: 0.9; }
.wave-crossfire .cf-spark.s7 { --ang: 270deg; --len: 1.1; }
.wave-crossfire .cf-spark.s8 { --ang: 315deg; --len: 0.85; }
/* 水波扩散：撞击后 4 圈同心环错峰由内向外大幅扩散淡出（最大直径约 400px） */
.wave-crossfire .cf-wave {
  left: var(--mid);
  top: var(--cy);
  width: 32px;
  height: 32px;
  margin: -16px 0 0 -16px;
  border-radius: var(--radius-full);
  border: 1px solid color-mix(in srgb, var(--accent) 22%, transparent);
  box-shadow: 0 0 6px color-mix(in srgb, var(--accent) 3%, transparent);
  opacity: 0;
  animation: wave-cf-ripple var(--cf-t) ease-out infinite;
}
.wave-crossfire .cf-wave.w2 { animation-delay: calc(var(--cf-t) * 0.08); }
.wave-crossfire .cf-wave.w3 { animation-delay: calc(var(--cf-t) * 0.16); }
.wave-crossfire .cf-wave.w4 { animation-delay: calc(var(--cf-t) * 0.24); }
.wave-crossfire .cf-dot {
  --from: calc(0% - var(--over-dot));
  --to: calc(100% + var(--over-dot));
  top: var(--cy);
  z-index: 5;
  width: 4px;
  height: 4px;
  margin-top: -2px;
  border-radius: var(--radius-full);
  background: var(--accent);
  box-shadow: 0 0 10px 2px color-mix(in srgb, var(--accent) 65%, transparent);
  animation: wave-cf-dot-r var(--cf-t) linear infinite;
}
.wave-crossfire .cf-dot.l {
  animation-name: wave-cf-dot-l;
}
.wave-crossfire .cf-dot.sub {
  opacity: 0.5;
  width: 3px;
  height: 3px;
  margin-top: -1.5px;
  --from: calc(0% - var(--over-dot) * 0.75);
  --to: calc(100% + var(--over-dot) * 0.75);
  box-shadow: 0 0 7px 1px color-mix(in srgb, var(--accent) 45%, transparent);
}
.wave-crossfire .cf-dot.u1,
.wave-crossfire .cf-dot.u2 { top: calc(var(--cy) - 16%); }
.wave-crossfire .cf-dot.d1,
.wave-crossfire .cf-dot.d2 { top: calc(var(--cy) + 16%); }
/* 悬停 Hero 时整组对射提速 */
.screen-hero:hover .wave-crossfire .cf-beam,
.screen-hero:hover .wave-crossfire .cf-head,
.screen-hero:hover .wave-crossfire .cf-dot,
.screen-hero:hover .wave-crossfire .cf-core,
.screen-hero:hover .wave-crossfire .cf-flash,
.screen-hero:hover .wave-crossfire .cf-slash,
.screen-hero:hover .wave-crossfire .cf-shock,
.screen-hero:hover .wave-crossfire .cf-spark,
.screen-hero:hover .wave-crossfire .cf-wave {
  animation-duration: calc(var(--cf-t) * 0.65);
}
.screen-hero:hover .wave-crossfire .cf-head.d2 {
  animation-delay: calc(var(--cf-t) * -0.325);
}
@keyframes wave-cf-beam {
  /* 常亮载体保证任意时刻左右屏边连续，真正射入感由两组错峰 cf-head 亮头承担 */
  0%, 100% { transform: scaleX(1); opacity: 0.45; }
  22% { transform: scaleX(1); opacity: 0.52; }
  44% { transform: scaleX(1); opacity: 0.62; }
  46% { transform: scaleX(1.02); opacity: 0.82; }
  49% { transform: scaleX(0.94); opacity: 0.68; }
  54% { transform: scaleX(1); opacity: 0.55; }
  78% { transform: scaleX(1); opacity: 0.45; }
}
@keyframes wave-cf-head-r {
  0% { left: calc(0% - var(--over-dot) - var(--head-w)); opacity: 1; }
  44%, 46% { left: calc(var(--mid) - var(--head-w)); opacity: 1; }
  54% { left: calc(var(--mid) + 90px); opacity: 1; }
  72%, 100% { left: calc(100% + var(--over-dot)); opacity: 1; }
}
@keyframes wave-cf-head-l {
  0% { left: calc(100% + var(--over-dot)); opacity: 1; }
  44%, 46% { left: var(--mid); opacity: 1; }
  54% { left: calc(var(--mid) - 90px - var(--head-w)); opacity: 1; }
  72%, 100% { left: calc(0% - var(--over-dot) - var(--head-w)); opacity: 1; }
}
@keyframes wave-cf-dot-r {
  0%, 4% { left: var(--from); opacity: 0; }
  12% { opacity: 1; }
  44% { left: var(--mid); opacity: 1; }
  48% { left: var(--mid); opacity: 1; transform: scale(1.9); }
  52% { transform: scale(1); opacity: 1; }
  72% { left: var(--to); opacity: 1; }
  80%, 100% { left: var(--to); opacity: 0; }
}
@keyframes wave-cf-dot-l {
  0%, 4% { left: var(--to); opacity: 0; }
  12% { opacity: 1; }
  44% { left: var(--mid); opacity: 1; }
  48% { left: var(--mid); opacity: 1; transform: scale(1.9); }
  52% { transform: scale(1); opacity: 1; }
  72% { left: var(--from); opacity: 1; }
  80%, 100% { left: var(--from); opacity: 0; }
}
@keyframes wave-cf-core {
  0%, 43% { opacity: 0; transform: scale(0.25); }
  46% { opacity: 1; transform: scale(1.25); }
  58% { opacity: 0.7; transform: scale(1.45); }
  78%, 100% { opacity: 0; transform: scale(1.75); }
}
@keyframes wave-cf-flash {
  0%, 44% { opacity: 0; transform: scale(0.15); }
  46% { opacity: 0.95; transform: scale(1.1); }
  50% { opacity: 0.6; transform: scale(1.45); }
  58%, 100% { opacity: 0; transform: scale(1.9); }
}
@keyframes wave-cf-slash {
  0%, 44% { opacity: 0; transform: scaleY(0.1); }
  46% { opacity: 0.95; transform: scaleY(1.15); }
  52% { opacity: 0.45; transform: scaleY(1.35); }
  60%, 100% { opacity: 0; transform: scaleY(1.5); }
}
@keyframes wave-cf-shock {
  0%, 45% { opacity: 0; transform: scale(0.2); }
  47% { opacity: 0.9; transform: scale(1.4); }
  58% { opacity: 0.35; transform: scale(4.2); }
  70%, 100% { opacity: 0; transform: scale(5.4); }
}
@keyframes wave-cf-spark {
  0%, 45% { opacity: 0; transform: rotate(var(--ang)) translateX(0) scaleX(0.2); }
  47% { opacity: 0.95; transform: rotate(var(--ang)) translateX(14px) scaleX(var(--len)); }
  56% { opacity: 0.5; transform: rotate(var(--ang)) translateX(48px) scaleX(1); }
  66%, 100% { opacity: 0; transform: rotate(var(--ang)) translateX(76px) scaleX(0.35); }
}
@keyframes wave-cf-ripple {
  0%, 45% { opacity: 0; transform: scale(0.2); }
  48% { opacity: 0.42; }
  68% { opacity: 0.2; }
  86%, 100% { opacity: 0; transform: scale(12.5); }
}
/* cell 只做定位与点击热区，不承载任何可见外框——可见部分全在 inner 上一起跳动。
   磁吸位移加在 cell 上（transform），漂浮在 inner 上，两层动画互不覆盖。 */
.wave-cell {
  position: absolute;
  display: block;
  width: 52px;
  height: 52px;
  text-decoration: none;
  z-index: 1;
  transform: translate(var(--mx, 0px), var(--my, 0px));
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1);

  &:hover {
    z-index: 3;
  }
}
.wave-inner {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--bento-line);
  border-radius: var(--radius-full);
  background: transparent;
  box-shadow: var(--bento-shadow);
  /* 每枚图标用各自的负延迟与时长，错落漂浮而非统一波浪 */
  animation: home-float 4s ease-in-out infinite;
  animation-delay: calc(var(--d) * -1);
  animation-duration: calc(3.2s + var(--d) * 0.9);
  transition: box-shadow 0.22s ease, border-color 0.22s ease;

  :deep(.p-icon) {
    position: relative;
    z-index: 1;
  }
}
.wave-cell:hover .wave-inner {
  animation-play-state: paused;
  box-shadow: var(--bento-shadow-hover);
  border-color: color-mix(in srgb, var(--wave-c) 60%, transparent);
}
/* 轨道环：图标外一圈虚线，各自错峰缓慢旋转 */
.wave-orbit {
  position: absolute;
  inset: -7px;
  border-radius: var(--radius-full);
  border: 1px dashed var(--wave-c);
  opacity: 0.42;
  pointer-events: none;
  animation: home-orbit 7s linear infinite;
  animation-delay: calc(var(--d) * -1);
}
/* 涟漪脉冲：从图标边缘向外扩散的光环，错峰循环 */
.wave-ripple {
  position: absolute;
  inset: 0;
  border-radius: var(--radius-full);
  border: 1px solid var(--wave-c);
  pointer-events: none;
  animation: home-ripple 3s ease-out infinite;
  animation-delay: calc(var(--d) * -1);
}
/* 融合 01：细实线轨道 + 项目色扫掠弧 + 双发光节点 */
.wave-track {
  position: absolute;
  inset: -9px;
  border-radius: var(--radius-full);
  border: 1px solid color-mix(in srgb, var(--wave-c) 22%, transparent);
  pointer-events: none;
}
.wave-sweep {
  position: absolute;
  inset: -12px;
  border-radius: var(--radius-full);
  background: conic-gradient(
    from 0deg,
    transparent 0 295deg,
    color-mix(in srgb, var(--wave-c) 10%, transparent) 320deg,
    color-mix(in srgb, var(--wave-c) 65%, transparent) 358deg,
    var(--wave-c) 360deg
  );
  -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 2px), #000 calc(100% - 2px));
  mask: radial-gradient(farthest-side, transparent calc(100% - 2px), #000 calc(100% - 2px));
  opacity: 0.68;
  pointer-events: none;
  animation: home-orbit 6s linear infinite;
  animation-delay: calc(var(--d) * -1);
  transition: opacity 0.2s ease;
}
.wave-nodes {
  position: absolute;
  inset: -9px;
  border-radius: var(--radius-full);
  pointer-events: none;
  animation: home-orbit 18s linear infinite;
  animation-delay: calc(var(--d) * -1);

  &::before,
  &::after {
    content: '';
    position: absolute;
    width: 5px;
    height: 5px;
    border-radius: var(--radius-full);
    background: var(--wave-c);
    box-shadow: 0 0 6px var(--wave-c);
  }

  &::before { top: -3px; left: calc(50% - 2.5px); }
  &::after { bottom: -3px; right: calc(50% - 2.5px); opacity: 0.55; }
}
.wave-cell:hover .wave-sweep {
  opacity: 1;
  animation-duration: 2.4s;
}
@keyframes home-float {
  0%, 100% { transform: translateY(6px); }
  50% { transform: translateY(-8px); }
}
@keyframes home-orbit {
  to { transform: rotate(360deg); }
}
@keyframes home-ripple {
  0% { transform: scale(1); opacity: 0.55; }
  80%, 100% { transform: scale(1.65); opacity: 0; }
}
/* hover 时该图标的装饰动效一起暂停，与 inner 的漂浮暂停保持一致 */
.wave-cell:hover .wave-orbit,
.wave-cell:hover .wave-ripple {
  animation-play-state: paused;
}
@media (prefers-reduced-motion: reduce) {
  .wave-inner,
  .wave-orbit,
  .wave-ripple,
  .wave-sweep,
  .wave-nodes {
    animation: none;
  }
  .wave-cell { transition: none; transform: none; }
  .wave-orbit, .wave-ripple, .wave-track, .wave-sweep, .wave-nodes { display: none; }
  .wave-crossfire { display: none; }
  .hero-title { animation: none; border-right-color: transparent; }
  .verse-col { animation: none; clip-path: none; opacity: 1; }
}
.fact {
  background: var(--bento-card);
  border: 1px solid var(--bento-line);
  border-radius: var(--radius-2xl);
  padding: var(--sp-14) 24px;
  min-width: 116px;
  box-shadow: var(--shadow-sm);
}
.fact-n {
  font-size: var(--fs-4xl);
  font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--bento-ink);
  line-height: 1;
}
.fact-l {
  font-size: var(--fs-xs-2);
  color: var(--bento-ink-mute);
  margin-top: 6px;
}

/* —— 区块标题 —— */
.sec-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  margin: var(--sp-44) 0 18px;

  h2 {
    font-size: var(--fs-3xl);
    font-weight: 600;
    letter-spacing: -0.02em;
    margin: 0;
    padding: 0;
    border: none;
    color: var(--bento-ink);
  }

  span {
    font-size: var(--fs-sm);
    color: var(--bento-ink-mute);
  }
}

/* —— Bento 网格 —— */
.bento {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--sp-14);
}
.tile {
  background: var(--bento-card);
  border: 1px solid var(--bento-line);
  border-radius: var(--radius-pill);
  padding: var(--sp-24);
  text-decoration: none;
  color: var(--bento-ink);
  box-shadow: var(--bento-shadow);
  transition: all 0.28s cubic-bezier(0.2, 0, 0, 1);
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-height: 212px;

  &:hover {
    transform: translateY(-4px) scale(1.01);
    box-shadow: var(--bento-shadow-hover);
  }

  &.wide {
    grid-column: span 2;
  }

  .badge {
    position: relative;
    width: 48px;
    height: 48px;
    border-radius: var(--radius-xl);
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: auto;
    background: transparent;
    border: 1px solid color-mix(in srgb, var(--badge-accent) 20%, transparent);
    transition: box-shadow 0.28s cubic-bezier(0.2, 0, 0, 1);

    /* 方案 D：四角 L 形 HUD 角标 */
    &::before {
      content: '';
      position: absolute;
      inset: -3px;
      pointer-events: none;
      background:
        linear-gradient(var(--badge-accent), var(--badge-accent)) 0 0 / 10px 2px no-repeat,
        linear-gradient(var(--badge-accent), var(--badge-accent)) 0 0 / 2px 10px no-repeat,
        linear-gradient(var(--badge-accent), var(--badge-accent)) 100% 0 / 10px 2px no-repeat,
        linear-gradient(var(--badge-accent), var(--badge-accent)) 100% 0 / 2px 10px no-repeat,
        linear-gradient(var(--badge-accent), var(--badge-accent)) 0 100% / 10px 2px no-repeat,
        linear-gradient(var(--badge-accent), var(--badge-accent)) 0 100% / 2px 10px no-repeat,
        linear-gradient(var(--badge-accent), var(--badge-accent)) 100% 100% / 10px 2px no-repeat,
        linear-gradient(var(--badge-accent), var(--badge-accent)) 100% 100% / 2px 10px no-repeat;
      opacity: 0.45;
      transition: opacity 0.2s;
    }

    /* 顶部细扫描虚线 */
    &::after {
      content: '';
      position: absolute;
      top: 9px;
      left: 22%;
      right: 22%;
      height: 1px;
      pointer-events: none;
      background: repeating-linear-gradient(
        to right,
        var(--badge-accent) 0 3px,
        transparent 3px 6px
      );
      opacity: 0.5;
    }
  }

  &:hover .badge {
    box-shadow: 0 0 18px color-mix(in srgb, var(--badge-accent) 24%, transparent);
  }

  &:hover .badge::before {
    opacity: 0.85;
  }

  h3 {
    font-size: var(--fs-2xl);
    font-weight: 600;
    letter-spacing: -0.02em;
    margin: var(--sp-20) 0 0;
    color: var(--bento-ink);
  }

  .full {
    font-size: var(--fs-sm-2);
    color: var(--bento-ink-mute);
    margin-top: 3px;
  }

  p {
    font-size: var(--fs-md);
    color: var(--bento-ink-soft);
    line-height: 1.55;
    margin: var(--sp-10) 0 0;
  }

  .tags {
    display: flex;
    gap: var(--sp-6);
    flex-wrap: wrap;
    margin-top: 14px;

    span {
      font-size: var(--fs-2xs);
      color: var(--bento-ink-soft);
      background: var(--bento-chip);
      padding: var(--sp-4) 9px;
      border-radius: var(--radius-lg);
    }
  }

  .ver {
    position: absolute;
    top: 22px;
    right: 22px;
    font-size: var(--fs-xs);
    font-weight: 600;
    color: var(--bento-ink-mute);
  }

  .arrow {
    position: absolute;
    bottom: 22px;
    right: 22px;
    font-size: var(--fs-xl);
    color: var(--bento-ink-mute);
    transition: transform 0.25s;
  }

  &:hover .arrow {
    transform: translateX(3px);
    color: var(--bento-accent);
  }

  /* 主推卡：两种主题下都是深色拼贴 */
  &.feature {
    background: var(--bento-feature);
    color: var(--on-feature);
    border: none;

    h3 {
      color: var(--on-feature);
    }

    .full,
    p {
      color: var(--on-feature-dim);
    }

    .ver {
      color: var(--on-feature-mute);
    }

    .tags span {
      background: var(--on-feature-tag);
      color: var(--on-feature-tag-ink);
    }

    &:hover .arrow {
      transform: translate(3px, -3px);
      color: var(--on-feature);
    }
  }
}

/* 宽卡横向铺开（≥561px）：左列项目身份（图标/标题/副名/标签），右列说明（版本/描述/箭头），
   填满 span 2 的右半留白；窄屏沿用上面的单列竖排，无需额外覆盖 */
@media (min-width: 561px) {
  .tile.wide {
    display: grid;
    grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr);
    grid-template-rows: auto auto 1fr auto;
    grid-template-areas:
      "badge  ver"
      "name   desc"
      "full   desc"
      "tags   arrow";
    column-gap: var(--sp-24);

    .badge { grid-area: badge; margin-bottom: 0; }
    h3 { grid-area: name; margin: var(--sp-20) 0 0; }
    .full { grid-area: full; }
    p { grid-area: desc; margin: var(--sp-20) 0 0; font-size: var(--fs-lg); }
    .tags { grid-area: tags; align-self: end; }
    .ver { grid-area: ver; position: static; justify-self: end; }
    .arrow { grid-area: arrow; position: static; justify-self: end; align-self: end; }
  }
}

/* —— 入场动画：SSR 首屏即显示，不依赖 JS —— */
.fade-up {
  animation: home-fade-up 0.5s ease both;
}
@keyframes home-fade-up {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 竖排诗词仅 PC 显示：足够宽的视口 + 精确指针（鼠标），平板/触屏/手机一律隐藏 */
@media (min-width: 1200px) and (hover: hover) and (pointer: fine) {
  .hero-verse { display: flex; }
}

@media (max-width: 900px) {
  .hero { grid-template-columns: 1fr; gap: var(--sp-30); text-align: center; }
  /* 单列布局放不下竖排诗词与贯穿对射，窄屏隐藏（默认已隐藏，这里再次明确） */
  .hero-verse, .wave-crossfire { display: none; }
  /* 窄屏标题需要换行，关闭打字机避免固定宽度截断 */
  .hero-title {
    white-space: normal;
    width: auto;
    max-width: none;
    overflow: visible;
    animation: none;
    border-right: none;
  }
  .hero-sub { margin: 0 auto; }
  .facts { justify-content: center; }
  .wave-grid { justify-self: center; max-width: 380px; height: 300px; }
  .bento { grid-template-columns: repeat(2, 1fr); }
  .tile.wide { grid-column: span 2; }
}
@media (max-width: 560px) {
  .bento-wrap { padding: 0 18px; }
  .hero { padding: var(--sp-36) 0 0; }
  .bento { grid-template-columns: 1fr; }
  .tile.wide { grid-column: span 1; }
  .sec-head { margin: var(--sp-36) 0 16px; }
  .wave-grid { max-width: 300px; height: 240px; }
  .wave-cell { width: 44px; height: 44px; border-radius: var(--radius-full); }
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
