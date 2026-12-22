<script setup>
// 右栏「本页目录」（模版 .toc）：// ON THIS PAGE + 01.. 编号 + 滚动高亮 + 当前章节计数
// 目录来源：useData().page.headers（构建期由 markdown 标题生成），一级 h2 平铺编号
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { onContentUpdated, useData } from 'vitepress'

const { page, theme } = useData()

const pad = (n) => String(n).padStart(2, '0')

// 章节来源优先级：
// 1) config.mjs 构建期注入的 h2（SSR 阶段即有目录，解决静态首屏为空）
// 2) VitePress page.headers
// 3) 客户端正文 DOM 的 h2（兜底）
function scannedHeads() {
  // 优先读 transformPageData 按页注入的当前页 h2（瘦身后每页只带自己的 heads）
  const injected = page.value?.frontmatter?.pageHeads
  if (Array.isArray(injected) && injected.length) return injected
  // 回退旧 theme.projectDocs（兼容缓存/未注入的页面）
  const rel = String(page.value?.relativePath || '')
  const m = rel.match(/^projects\/([^/]+)\//)
  if (!m) return []
  const heads = theme.value?.projectDocs?.[m[1]]?.heads || {}
  return heads['/' + rel.replace(/\.md$/, '')] || []
}

const fallbackHeaders = ref([])

// SSR 也取得到数据，故用 computed 而非空 ref
const list = computed(() => {
  const fromScan = scannedHeads()
  if (fromScan.length) return fromScan
  const fromData = (page.value.headers || []).filter((h) => h.level === 2)
  if (fromData.length) return fromData
  return fallbackHeaders.value
})

const active = ref(0)
let els = []
let ticking = false

function collect() {
  if (typeof document === 'undefined') {
    els = []
    return
  }
  // 扫描数据与 page.headers 都缺时才回退到正文 DOM
  if (!scannedHeads().length && !(page.value.headers || []).some((h) => h.level === 2)) {
    fallbackHeaders.value = Array.from(document.querySelectorAll('.doc-main .vp-doc h2')).map((el) => {
      const clone = el.cloneNode(true)
      clone.querySelectorAll('.header-anchor').forEach((a) => a.remove())
      return {
        level: 2,
        slug: el.id,
        title: (clone.textContent || '').replace(/\s+/g, ' ').trim(),
        link: '#' + el.id,
      }
    })
  }
  els = list.value.map((h) => document.getElementById(h.slug))
}

function measure() {
  ticking = false
  if (!els.length || typeof window === 'undefined') return
  // 命中线放在固定顶栏下方 140px，跨过标题即视为当前节
  const line = (window.innerHeight ? 0 : 0) + 140
  let idx = 0
  els.forEach((el, i) => {
    if (el && el.getBoundingClientRect().top <= line) idx = i
  })
  // 已滚到底部时锁定最后一节（短页面最后几节无法越过命中线）
  if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 4) {
    idx = els.length - 1
  }
  active.value = idx
}

function onScroll() {
  if (ticking) return
  ticking = true
  requestAnimationFrame(measure)
}

function refresh() {
  collect()
  measure()
}

onMounted(() => {
  refresh()
  window.addEventListener('scroll', onScroll, { passive: true })
  window.addEventListener('resize', refresh)
})

onUnmounted(() => {
  window.removeEventListener('scroll', onScroll)
  window.removeEventListener('resize', refresh)
})

// 路由切换 / markdown 重渲染后重新取样
onContentUpdated(() => refresh())
watch(() => page.value?.relativePath, () => refresh())

const count = computed(() => list.value.length)
</script>

<template>
  <aside class="doc-toc" aria-label="本页目录">
    <div class="toc-t"><span>// ON THIS PAGE</span><b>{{ pad(count) }}</b></div>
    <ol v-if="count">
      <li v-for="(h, i) in list" :key="h.slug" :class="{ active: active === i }">
        <a :href="h.link || ('#' + h.slug)">{{ h.title }}</a>
      </li>
    </ol>
    <div class="toc-foot">
      当前章节 <b>{{ pad(active + 1) }} / {{ pad(count) }}</b><br />滚动以更新高亮
    </div>
  </aside>
</template>

<style scoped lang="scss">
.doc-toc {
  position: sticky;
  top: calc(var(--vp-nav-height, 64px) + 20px);
  font-family: var(--font-mono, "Cascadia Code", Consolas, monospace);
}

.toc-t {
  display: flex;
  justify-content: space-between;
  gap: var(--sp-8);
  padding-bottom: 12px;
  margin-bottom: 10px;
  border-bottom: 1px solid var(--border);
  font-size: var(--fs-3xs);
  letter-spacing: 0.14em;
  color: var(--text-mute);

  b {
    color: var(--accent);
    font-weight: 500;
  }
}

ol {
  list-style: none;
  counter-reset: toc;
  margin: 0;
  padding: 0;
}

li {
  counter-increment: toc;
  display: flex;
  gap: var(--sp-9);
  align-items: baseline;
  padding: 0;
  margin: 0;
  border-left: 2px solid transparent;
  cursor: pointer;

  &::before {
    content: none;
  }

  a {
    display: flex;
    gap: var(--sp-9);
    align-items: baseline;
    width: 100%;
    padding: var(--sp-7) 10px;
    font-size: var(--fs-xs-2);
    line-height: 1.5;
    color: var(--text-dim);
    text-decoration: none;
    transition: color 0.18s, background 0.18s;

    &::before {
      content: counter(toc, decimal-leading-zero);
      font-size: var(--fs-3xs);
      color: var(--text-mute);
    }
  }

  &:hover a {
    color: var(--text);
    background: var(--bg-hover);
  }

  &.active {
    border-left-color: var(--accent);
    background: var(--accent-dim);

    a {
      color: var(--accent);

      &::before {
        color: var(--accent);
      }
    }
  }
}

.toc-foot {
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid var(--border);
  font-size: var(--fs-3xs);
  line-height: 1.7;
  color: var(--text-mute);

  b {
    color: var(--accent);
    font-weight: 500;
  }
}
</style>