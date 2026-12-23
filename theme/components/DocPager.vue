<script setup>
// 文档底部「上一篇 / 下一篇」翻页：顺序与左侧 DocTree 严格一致，
// 不跨项目（总览无上篇、第三方依赖无下篇）。链接保留真实 .html / 尾斜杠，
// 与 cleanUrls:false 的静态产物一致，新标签打开与爬虫抓取均可直达。
import { computed } from 'vue'
import { useData, withBase } from 'vitepress'
import { projects } from '../data/site.js'

const { page } = useData()

function norm(p) {
  return String(p || '')
    .replace(/\.html$/, '')
    .replace(/\/index$/, '/')
    .replace(/\/+$/, '')
}

const pad = (n) => String(n).padStart(2, '0')

// 与 DocTree 相同的序列：总览 → 顶层子页 → 各分组 → 第三方依赖
const entries = computed(() => {
  const rel = String(page.value?.relativePath || '')
  const m = rel.match(/^projects\/([^/]+)\//)
  if (!m) return []
  const id = m[1]
  const pd = page.value?.frontmatter?.projectDoc
  const list = [{ name: '总览', href: `/projects/${id}/` }]
  const top = pd?.top?.length
    ? pd.top
    : (projects.find((p) => p.id === id)?.subprojects || []).map((s) => ({
        name: s.name,
        href: s.path.endsWith('/') ? s.path : s.path.replace(/\.html$/, '') + '.html',
      }))
  for (const it of top) list.push({ name: it.name, href: it.href })
  for (const g of pd?.groups || []) {
    for (const it of g.items) list.push({ name: it.name, href: it.href })
  }
  list.push({ name: '第三方依赖', href: `/projects/${id}/deps.html` })
  return list
})

const currentIdx = computed(() => {
  const rel = String(page.value?.relativePath || '')
  if (!rel) return -1
  const cur = norm('/' + rel.replace(/\.md$/, ''))
  return entries.value.findIndex((it) => norm(it.href) === cur)
})

const prev = computed(() =>
  currentIdx.value > 0 ? entries.value[currentIdx.value - 1] : null
)
const next = computed(() =>
  currentIdx.value >= 0 && currentIdx.value < entries.value.length - 1
    ? entries.value[currentIdx.value + 1]
    : null
)
const position = computed(() =>
  currentIdx.value >= 0 ? `${pad(currentIdx.value + 1)} / ${pad(entries.value.length)}` : ''
)
</script>

<template>
  <nav v-if="currentIdx >= 0" class="doc-pager" aria-label="文档翻页">
    <div class="dp-meta">
      <span>// DOC NAV</span>
      <b>{{ position }}</b>
    </div>
    <div class="dp-grid">
      <a v-if="prev" class="dp-card dp-prev" :href="withBase(prev.href)" rel="prev">
        <span class="dp-label">‹ PREV</span>
        <span class="dp-title">{{ prev.name }}</span>
      </a>
      <span v-else class="dp-card dp-empty" aria-hidden="true"></span>
      <a v-if="next" class="dp-card dp-next" :href="withBase(next.href)" rel="next">
        <span class="dp-label">NEXT ›</span>
        <span class="dp-title">{{ next.name }}</span>
      </a>
      <span v-else class="dp-card dp-empty" aria-hidden="true"></span>
    </div>
  </nav>
</template>

<style scoped lang="scss">
.doc-pager {
  margin-top: 56px;
  padding-top: var(--sp-18);
  border-top: 1px solid var(--border);
}

.dp-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--sp-12);
  font-family: var(--font-mono, "Cascadia Code", Consolas, monospace);
  font-size: var(--fs-3xs);
  letter-spacing: 0.14em;
  color: var(--text-mute);

  b {
    color: var(--accent);
    font-weight: 500;
    letter-spacing: 0.08em;
  }
}

.dp-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--sp-14);
}

.dp-card {
  display: flex;
  flex-direction: column;
  gap: var(--sp-8);
  min-width: 0;
  padding: var(--sp-14) 16px;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  text-decoration: none;
  transition: background 0.18s, border-color 0.18s;
}

.dp-next {
  text-align: right;
  align-items: flex-end;
}

.dp-label {
  font-family: var(--font-mono, "Cascadia Code", Consolas, monospace);
  font-size: var(--fs-3xs);
  letter-spacing: 0.14em;
  color: var(--accent);
}

.dp-title {
  font-size: var(--fs-sm);
  color: var(--text);
  line-height: 1.45;
  overflow-wrap: anywhere;
  transition: color 0.18s;
}

a.dp-card:hover {
  background: var(--bg-hover);
  border-color: var(--border-strong);

  .dp-title {
    color: var(--accent);
  }
}

.dp-empty {
  visibility: hidden;
}

@media (max-width: 820px) {
  .dp-grid {
    grid-template-columns: 1fr;
  }
  .dp-empty {
    display: none;
  }
  .dp-next {
    text-align: left;
    align-items: flex-start;
  }
}
</style>
