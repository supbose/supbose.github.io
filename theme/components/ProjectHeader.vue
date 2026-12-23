<script setup>
// 通栏 Hero 卡片（模版 .detail-header）：图标 / 编号 / 标题 / 描述 / 标签 / 操作按钮 / 四列 meta
// 只读当前页 frontmatter，容器与返回链接由 DocLayout 负责，便于总览页与子页复用同一套视觉。
import { computed } from 'vue'
import { useData, useRoute, withBase } from 'vitepress'
import { projects } from '../data/site.js'

const props = defineProps({
  // 左上编号行，如 `QSM · OVERVIEW`；缺省回落到标题
  label: { type: String, default: '' },
  // 子页/依赖页用紧凑档：标题与内边距收一档
  compact: { type: Boolean, default: false },
})

const { frontmatter } = useData()
const route = useRoute()

const fm = computed(() => frontmatter.value || {})
const title = computed(() => fm.value.title || fm.value.name || 'project')
// 标题尾部括号内容（如「聚合音乐 (QSM)」的 (QSM)）用强调色描出
const titleMain = computed(() => (title.value.match(/^(.*?)\s*(\([^)]*\))\s*$/) || [])[1] || title.value)
const titleAccent = computed(() => (title.value.match(/^(.*?)\s*(\([^)]*\))\s*$/) || [])[2] || '')

const tagline = computed(() => fm.value.tagline || '')
const tags = computed(() => fm.value.tags || [])
const icon = computed(() => fm.value.icon || '')
// 当前项目 id（/projects/<id>/...），供头部图标回退与开源徽章共用
// 与 DocLayout 一致剥离 .html：SPA 从首页跳到 /projects/<id>.html 时，
// 不剥离会导致开源徽章查不到项目、子页图标回退成 /icons/<id>.html-header.png（404）。
const projectId = computed(() => (route.path.match(/^\/projects\/([^/]+)(?:\/|$)/) || [])[1]?.replace(/\.html$/, '') || '')
// 详情页可用 headerIcon 单独指定图标（首页卡片仍读 projects.js 的 icon），headerIconLarge 只放大头部这一处
// 子文档页没写 headerIcon 时，自动用所属项目的统一头部图标 /icons/<id>-header.png，
// 保证项目总览页与下面各内容页顶部图标一致；非项目页仍回退到 frontmatter.icon。
const headerIcon = computed(() =>
  fm.value.headerIcon ||
  (projectId.value ? `/icons/${projectId.value}-header.png` : icon.value)
)
// 项目子页（未显式配 headerIcon）自动沿用总览页的图标规格：放大档 / 80px / 透明底。
// 显式写在 frontmatter 里的值优先级最高，非项目页仍用原来的默认档。
const useProjectIconSpec = computed(() => !!projectId.value && !fm.value.headerIcon)
const headerIconLarge = computed(() =>
  fm.value.headerIconLarge === undefined ? useProjectIconSpec.value : !!fm.value.headerIconLarge
)
// 图标显示尺寸（px），仅 frontmatter 显式给出时以行内样式覆盖 CSS 默认档
const headerIconSize = computed(() =>
  fm.value.headerIconSize === undefined
    ? (useProjectIconSpec.value ? 80 : 0)
    : (Number(fm.value.headerIconSize) || 0)
)
const iconBg = computed(() =>
  fm.value.iconBg ||
  (useProjectIconSpec.value ? 'transparent' : 'linear-gradient(135deg, var(--accent-fixed-16), var(--accent-fixed-04))')
)
const iconIsImage = computed(() => /\.(png|svg|jpe?g|webp|gif)$/i.test(headerIcon.value))

const version = computed(() => fm.value.version || '')
const platform = computed(() => fm.value.platform || '')
const type = computed(() => fm.value.type || '')
const stack = computed(() => fm.value.stack || fm.value.lang || '')

const github = computed(() => fm.value.github || '')
const download = computed(() => fm.value.download || '')
const website = computed(() => fm.value.website || '')

// 开源标识：按路由 /projects/<id>/ 在 projects.js 找项目，带 openSource 字段才显示
// 字段形如 openSource: { license, notice }：双段徽章左段 license、右段协议名，整枚跳站内协议页
const openSource = computed(() => projects.find((p) => p.id === projectId.value)?.openSource || null)
const hasSeal = computed(() => !!openSource.value)
const licenseHref = computed(() => withBase(`/projects/${projectId.value}/license/PROJECT_NOTICE.html`))
const sealLabel = computed(() => {
  const o = openSource.value
  if (!o) return ''
  return [o.notice, o.license].filter(Boolean).join(' · ')
})

const hasLinks = computed(() => !!(download.value || github.value || website.value))
// 内容子页（compact）不显示四列 meta：PLATFORM/VERSION/TYPE/STACK 由 config.mjs 注入，
// 与所属项目总览页完全重复，只留标题 + tagline 让头部更紧凑。
// 图标 / 标题字号 / padding 仍与总览页对齐（用户此前明确要求，不动）。
const metaCells = computed(() => {
  if (props.compact) return []
  return [
    { k: 'PLATFORM', v: platform.value },
    { k: 'VERSION', v: version.value, accent: true },
    { k: 'TYPE', v: type.value },
    { k: 'STACK', v: stack.value },
  ].filter((c) => c.v)
})
</script>

<template>
  <header class="detail-header" :class="{ compact: props.compact }">
    <div class="h-main">
      <div class="h-icon" :class="{ large: headerIconLarge }" :style="{ background: iconBg }">
        <img v-if="iconIsImage" class="icon-img" :src="withBase(headerIcon)" :alt="title"
          loading="lazy" decoding="async"
          :style="headerIconSize ? { width: headerIconSize + 'px', height: headerIconSize + 'px' } : null" />
        <span v-else class="glyph">{{ headerIcon }}</span>
      </div>

      <div class="h-info">
        <div class="h-id"><span class="dot">●</span>// {{ label || title }}</div>
        <h1 class="h-title">
          {{ titleMain }}<em v-if="titleAccent"> {{ titleAccent }}</em>
        </h1>
        <p v-if="tagline" class="h-tag">{{ tagline }}</p>
        <div v-if="tags.length" class="tags">
          <span v-for="tag in tags" :key="tag" class="tag">{{ tag }}</span>
        </div>
      </div>

      <!-- 开源标识：方案3 双段徽章（shields 风格），位于按钮左侧；整枚跳站内「开源协议与声明」页 -->
      <div v-if="hasSeal" class="h-seal">
        <a class="seal-badge" :href="licenseHref" :title="sealLabel" :aria-label="`${title} ${sealLabel}`">
          <span class="badge-label">license</span>
          <span class="badge-value">{{ openSource.license }}</span>
        </a>
      </div>

      <div v-if="hasLinks" class="h-links">
        <a v-if="download" class="btn primary" :href="download" target="_blank" rel="noopener">
          <span>↓</span> 下载应用
        </a>
        <a v-if="github" class="btn" :href="github" target="_blank" rel="noopener">
          <span>⌥</span> 源码仓库
        </a>
        <a v-if="website" class="btn" :href="website" target="_blank" rel="noopener">
          <span>◉</span> 官方网站
        </a>
      </div>
    </div>

    <div v-if="metaCells.length" class="h-meta">
      <div v-for="c in metaCells" :key="c.k" class="meta">
        <div class="meta-k">{{ c.k }}</div>
        <div class="meta-v" :class="{ acc: c.accent }">{{ c.v }}</div>
      </div>
    </div>
  </header>
</template>

<style scoped lang="scss">
/* 等宽字体栈在 id / tag / btn / meta 重复，抽为 SCSS 变量（带引号，插值需保留） */
$mono: var(--font-mono, "Cascadia Code", Consolas, monospace);

/* 通栏 Hero：位于三栏网格之上，占满 1240 版心 */
.detail-header {
  position: relative;
  margin-top: 16px;
  padding: var(--sp-28);
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  overflow: hidden;

  /* 左上电青角标（横 32 / 竖 32） */
  &::before,
  &::after {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    background: var(--accent);
  }

  &::before {
    width: 32px;
    height: 2px;
  }

  &::after {
    width: 2px;
    height: 32px;
  }
}

.h-main {
  display: flex;
  gap: var(--sp-20);
  align-items: flex-start;
}

.h-icon {
  width: 72px;
  height: 72px;
  flex: none;
  align-self: center;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-2xl);
  position: relative;

  /* 电青角标沿容器圆角走：用圆角 L 形边框替代原来的直角双线，避免与 12px 圆角脱节 */
  &::before {
    content: "";
    position: absolute;
    top: -1px;
    left: -1px;
    width: 28px;
    height: 28px;
    border-top: 2px solid var(--accent);
    border-left: 2px solid var(--accent);
    border-top-left-radius: var(--radius-2xl);
    pointer-events: none;
  }

  .icon-img {
    width: 40px;
    height: 40px;
    object-fit: contain;
    display: block;
  }

  .glyph {
    font-size: var(--fs-34);
    line-height: 1;
    display: flex;
    align-items: center;
    justify-content: center;
  }
}

/* 头部放大档：仅 frontmatter 显式 headerIconLarge: true 的页面生效，首页卡片与其它项目不受影响 */
.h-icon.large {
  width: 96px;
  height: 96px;

  .icon-img {
    width: 64px;
    height: 64px;
  }
}

.h-info {
  flex: 1;
  min-width: 0;
}

.h-id {
  font-family: $mono;
  font-size: var(--fs-xs);
  letter-spacing: 0.1em;
  color: var(--text-mute);
  margin-bottom: 10px;

  .dot {
    color: var(--accent);
    margin-right: 8px;
  }
}

.h-title {
  font-size: clamp(30px, 4vw, 44px);
  font-weight: 700;
  letter-spacing: -0.035em;
  line-height: 1.1;
  margin: 0 0 12px;
  color: var(--text);

  em {
    font-style: normal;
    color: var(--accent);
  }
}

.h-tag {
  font-size: var(--fs-base);
  line-height: 1.65;
  color: var(--text-dim);
  max-width: 620px;
  margin: 0 0 16px;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: var(--sp-6);
}

.tag {
  font-family: $mono;
  font-size: var(--fs-3xs);
  padding: var(--sp-3) 9px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  color: var(--text-dim);
}

/* 开源标识：方案3 双段徽章（shields 风格）——左段 license 深底白字，右段协议名电青底深字 */
.h-seal {
  flex: none;
  align-self: center;
  display: flex;
  align-items: center;
  justify-content: center;
}

.seal-badge {
  display: inline-flex;
  align-items: stretch;
  height: 20px;
  border-radius: var(--radius-xs);
  overflow: hidden;
  font-family: $mono;
  font-size: var(--fs-3xs);
  line-height: 1;
  text-decoration: none;
  white-space: nowrap;
  transition: filter 0.18s, box-shadow 0.18s;

  &:hover {
    filter: brightness(1.12);
    box-shadow: 0 0 0 3px var(--accent-dim);
  }

  .badge-label {
    display: inline-flex;
    align-items: center;
    padding: 0 7px;
    background: var(--bg-elev-2);
    color: var(--text-dim);
    border: 1px solid var(--border-strong);
    border-right: none;
  }

  .badge-value {
    display: inline-flex;
    align-items: center;
    max-width: 210px;
    padding: 0 7px;
    overflow: hidden;
    text-overflow: ellipsis;
    background: var(--accent);
    color: var(--ink-on-accent);
    border: 1px solid var(--accent);
    font-weight: 500;
  }
}

.h-links {
  flex: none;
  display: flex;
  flex-direction: column;
  gap: var(--sp-8);
  margin-top: 4px;
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--sp-7);
  padding: var(--sp-9) 16px;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius);
  font-family: $mono;
  font-size: var(--fs-sm);
  color: var(--text-dim);
  text-decoration: none;
  white-space: nowrap;
  transition: color 0.18s, border-color 0.18s, background 0.18s;

  &:hover {
    color: var(--accent);
    border-color: var(--accent);
    background: var(--accent-dim);
  }

  &.primary {
    background: var(--accent);
    border-color: var(--accent);
    color: var(--ink-on-accent);
    font-weight: 700;

    &:hover {
      filter: brightness(1.12);
      color: var(--ink-on-accent);
    }
  }
}

/* 四列 meta 条 */
.h-meta {
  margin-top: 22px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--sp-16);

  /* 字段不足四列时（子页只有 STACK 等）按实际数量铺满，避免留空 */
  &:has(.meta:only-child) {
    grid-template-columns: 1fr;
  }

  &:has(.meta:nth-child(3):last-child) {
    grid-template-columns: repeat(3, 1fr);
  }

  &:has(.meta:nth-child(2):last-child) {
    grid-template-columns: repeat(2, 1fr);
  }
}

.meta-k {
  font-family: $mono;
  font-size: var(--fs-3xs);
  letter-spacing: 0.12em;
  color: var(--text-mute);
  margin-bottom: 7px;
}

.meta-v {
  font-family: $mono;
  font-size: var(--fs-sm);
  color: var(--text);

  &.acc {
    color: var(--accent);
  }
}

/* 子页/依赖页：头部规格与总览页对齐（用户「头部高度不对」）。
   原紧凑档 padding 22/26、标题 22~30px、tag 12px 会让内容页头部比总览页矮一档，
   这里统一到总览页的 28 padding / 30~44px 标题 / 16px tag 间距。 */
.detail-header.compact {
  padding: var(--sp-28);
}
.compact .h-icon {
  width: 60px;
  height: 60px;
  border-radius: var(--radius-xl);

  .icon-img {
    width: 32px;
    height: 32px;
  }
}
/* 内容页沿用总览页图标规格时，覆盖 compact 的 60px/小圆角，与 .h-icon.large 的 96px 容器对齐 */
.compact .h-icon.large {
  width: 96px;
  height: 96px;
  border-radius: var(--radius-2xl);
}
.compact .h-title {
  font-size: clamp(30px, 4vw, 44px);
  margin-bottom: 12px;
}
.compact .h-tag {
  margin-bottom: 16px;
}

@media (max-width: 720px) {
  .detail-header,
  .detail-header.compact {
    padding: var(--sp-22) 18px;
  }
  .h-main {
    flex-wrap: wrap;
  }
  .h-seal {
    /* 强制独占一行：否则 420~504px 区间内 h-icon(72)+seal(236) 恰好占满 flex 首行，
       h-info 因 min-width:0 被压到近 0 → 标题逐字竖排 */
    flex-basis: 100%;
    margin-left: 0;
  }
  .h-links {
    flex-direction: row;
    flex-wrap: wrap;
    width: 100%;
  }
  .h-meta {
    grid-template-columns: repeat(2, 1fr) !important;
  }
}
</style>