<script setup>
// 通栏 Hero 卡片（模版 .detail-header）：图标 / 编号 / 标题 / 描述 / 标签 / 操作按钮 / 四列 meta
// 只读当前页 frontmatter，容器与返回链接由 DocLayout 负责，便于总览页与子页复用同一套视觉。
import { computed } from 'vue'
import { useData, useRoute, withBase } from 'vitepress'
import { site } from '../data/site.js'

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
const iconBg = computed(() => fm.value.iconBg || 'linear-gradient(135deg, var(--accent-fixed-16), var(--accent-fixed-04))')
const iconIsImage = computed(() => /\.(png|svg|jpe?g|webp|gif)$/i.test(icon.value))

const version = computed(() => fm.value.version || '')
const platform = computed(() => fm.value.platform || '')
const type = computed(() => fm.value.type || '')
const stack = computed(() => fm.value.stack || fm.value.lang || '')

const github = computed(() => fm.value.github || '')
const download = computed(() => fm.value.download || '')
const website = computed(() => fm.value.website || '')

// 开源标识：按路由 /projects/<id>/ 在 site.openSourceProjects 中找配置，命中才显示
// 配置项形如 { id, license, notice, licenseUrl }：芯片显示 notice · license，协议名可跳协议原文
const projectId = computed(() => (route.path.match(/^\/projects\/([^/]+)(?:\/|$)/) || [])[1] || '')
const openSource = computed(() => site.openSourceProjects.find((p) => p.id === projectId.value) || null)
const hasSeal = computed(() => !!openSource.value)
const licenseUrl = computed(() => openSource.value?.licenseUrl || '')
const sealLabel = computed(() => {
  const o = openSource.value
  if (!o) return ''
  return [o.notice, o.license].filter(Boolean).join(' · ')
})

const hasLinks = computed(() => !!(download.value || github.value || website.value))
const metaCells = computed(() =>
  [
    { k: 'PLATFORM', v: platform.value },
    { k: 'VERSION', v: version.value, accent: true },
    { k: 'TYPE', v: type.value },
    { k: 'STACK', v: stack.value },
  ].filter((c) => c.v)
)
</script>

<template>
  <header class="detail-header" :class="{ compact: props.compact }">
    <div class="h-main">
      <div class="h-icon" :style="{ background: iconBg }">
        <img v-if="iconIsImage" class="icon-img" :src="withBase(icon)" :alt="title" />
        <span v-else class="glyph">{{ icon }}</span>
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

      <!-- 开源标识：状态灯芯片，位于按钮左侧；协议名可跳协议原文 -->
      <div v-if="hasSeal" class="h-seal">
        <span class="seal-chip" role="img" :aria-label="`${title} ${sealLabel}`">
          <span class="seal-dot"></span>
          <span class="seal-label">{{ openSource.notice }}</span>
          <span class="seal-sep">·</span>
          <a v-if="licenseUrl" class="seal-license" :href="licenseUrl" target="_blank" rel="noopener">{{ openSource.license }}</a>
          <span v-else class="seal-label">{{ openSource.license }}</span>
        </span>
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

  &::before,
  &::after {
    content: "";
    position: absolute;
    top: -1px;
    left: -1px;
    background: var(--accent);
  }

  &::before {
    width: 18px;
    height: 2px;
  }

  &::after {
    width: 2px;
    height: 18px;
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

/* 开源标识：状态灯芯片，电青描边 + 脉冲圆点，与控制台语言一致 */
.h-seal {
  flex: none;
  align-self: center;
  display: flex;
  align-items: center;
  justify-content: center;
}

.seal-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: var(--sp-6) 11px;
  border: 1px solid var(--accent);
  border-radius: var(--radius-pill);
  background: var(--accent-dim);
  color: var(--accent);
  font-family: $mono;
  font-size: var(--fs-3xs);
  letter-spacing: 0.06em;
  text-decoration: none;
  white-space: nowrap;
  transition: background 0.18s, box-shadow 0.18s;

  &:hover {
    background: rgba(53, 168, 189, 0.2);
    box-shadow: 0 0 0 3px var(--accent-dim);
  }
}

.seal-sep {
  color: var(--accent);
  opacity: 0.6;
}

.seal-license {
  color: var(--accent);
  text-decoration: none;
  border-bottom: 1px dashed var(--accent);
  line-height: 1;
  &:hover {
    opacity: 0.75;
  }
}

.seal-dot {
  width: 6px;
  height: 6px;
  flex: none;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 6px var(--accent-glow);
  animation: seal-pulse 2s ease-in-out infinite;
}

@keyframes seal-pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

@media (prefers-reduced-motion: reduce) {
  .seal-dot { animation: none; }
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

/* 子页/依赖页：紧凑档（平铺选择器，保持原特异性 0,2,0） */
.detail-header.compact {
  padding: var(--sp-22) 26px;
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
.compact .h-title {
  font-size: clamp(22px, 2.6vw, 30px);
  margin-bottom: 10px;
}
.compact .h-tag {
  margin-bottom: 12px;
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
    align-self: flex-start;
    margin-left: auto;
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