<script setup>
// 右栏「本页目录」（模版 .toc）：// ON THIS PAGE + 01.. 编号 + 滚动高亮 + 当前章节计数
// 目录来源：useData().page.headers（构建期由 markdown 标题生成），一级 h2 平铺编号
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { onContentUpdated, useData, useRoute } from 'vitepress'

const { page } = useData()
const route = useRoute()

const pad = (n) => String(n).padStart(2, '0')

// 章节来源：优先用 VitePress 页面数据 page.headers；自定义布局下该数据可能为空，
// 此时回退到直接从正文 DOM 读取 h2（VitePress 已为每个标题生成 id 锚点）
const headers = ref([])

const list = computed(() => headers.value)

const active = ref(0)
let els = []
let ticking = false

function collect() {
  if (typeof document === 'undefined') {
    els = []
    return
  }
  const fromData = (page.value.headers || []).filter((h) => h.level === 2)
  if (fromData.length) {
    headers.value = fromData
  } else {
    headers.value = Array.from(document.querySelectorAll('.doc-main .vp-doc h2')).map((el) => {
      const clone = el.cloneNode(true)
      clone.querySelectorAll('.header-anchor').forEach((a) => a.remove())
      return {
        level: 2,
        slug: el.id,
        title: (clone.textContent || '').replace(/s+/g, ' ').trim(),
        link: '#' + el.id,
      }
    })
  }
  els = headers.value.map((h) => document.getElementById(h.slug))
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
watch(() => route.path, () => refresh())

const count = computed(() => list.value.length)
</script>

<template>
  <aside class="doc-toc" aria-label="本页目录">
    <div class="toc-t"><span>// ON THIS PAGE</span><b>{{ pad(count) }}</b></div>
    <ol v-if="count">
      <li v-for="(h, i) in list" :key="h.slug" :class="{ active: active === i }">
        <a :href="h.link">{{ h.title }}</a>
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