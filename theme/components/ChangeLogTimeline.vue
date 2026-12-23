<script setup>
// 更新日志时间轴：数据由 config.mjs 构建期解析根 CHANGELOG.md 注入 frontmatter，
// 组件只负责渲染。最新版本节点高亮，每个版本内按提交类型分组、彩色圆点区分。
// 仅渲染变更描述：commit 短哈希与变更文件列表刻意不显示，描述本身保留为跳转链接。
// 分页：纯前端按版本切片（每页 PAGE_SIZE 个），页码不进网址；翻页后滚回时间轴顶部。
import { useData } from 'vitepress'
import { computed, ref, nextTick } from 'vue'

const { page } = useData()
const releases = computed(() => page.value.frontmatter.changelog || [])
const currentVersion = computed(() => releases.value[0]?.version || '')
const total = computed(() => releases.value.length)
const lastDate = computed(() => releases.value[0]?.date || '')

const PAGE_SIZE = 10
const timelineRef = ref(null)
const pageIndex = ref(1)
const pageCount = computed(() => Math.max(1, Math.ceil(total.value / PAGE_SIZE)))
const paged = computed(() => {
  const start = (pageIndex.value - 1) * PAGE_SIZE
  return releases.value.slice(start, start + PAGE_SIZE)
})
// 全局索引：让 LATEST 高亮只落在真正的最新版本上，翻页后不会误标当前页首条
const globalIndex = (i) => (pageIndex.value - 1) * PAGE_SIZE + i

// 页码窗口：页数少时全列；多时显示首尾 + 当前邻页，中间用省略号
const pageNumbers = computed(() => {
  const n = pageCount.value
  const cur = pageIndex.value
  if (n <= 12) return Array.from({ length: n }, (_, i) => i + 1)
  const out = [1]
  if (cur > 4) out.push('…')
  const from = Math.max(2, cur - 1)
  const to = Math.min(n - 1, cur + 1)
  for (let p = from; p <= to; p++) out.push(p)
  if (cur < n - 3) out.push('…')
  out.push(n)
  return out
})

function go(p) {
  if (typeof p !== 'number' || p < 1 || p > pageCount.value || p === pageIndex.value) return
  pageIndex.value = p
  nextTick(() => timelineRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' }))
}
</script>

<template>
  <div class="cl-page">
    <header class="cl-head">
      <div class="cl-eyebrow">Project Log</div>
      <h1>更新日志</h1>
      <p class="cl-lede">记录站点与文档的版本演进。点击任意变更条目可跳转至对应的代码提交。</p>
      <div class="cl-stats">
        <div class="cl-stat latest"><b>v{{ currentVersion }}</b><span>当前版本</span></div>
        <div class="cl-stat"><b>{{ total }}</b><span>个版本</span></div>
        <div class="cl-stat"><b>{{ lastDate }}</b><span>最近更新</span></div>
      </div>
    </header>

    <main class="cl-timeline" ref="timelineRef">
      <article
        v-for="(rel, i) in paged"
        :key="rel.version"
        class="cl-release"
        :class="{ current: globalIndex(i) === 0 }"
      >
        <div class="cl-card">
          <div class="cl-card-head">
            <span class="cl-ver">{{ rel.version }}</span>
            <span class="cl-date">{{ rel.date }}</span>
            <span v-if="globalIndex(i) === 0" class="cl-latest">LATEST</span>
          </div>
          <div class="cl-card-body">
            <div v-for="g in rel.groups" :key="g.name" class="cl-group">
              <div class="cl-group-title">
                <span class="cl-dot" :class="'tone-' + g.tone"></span>{{ g.name }}
              </div>
              <ul class="cl-commits">
                <li v-for="c in g.commits" :key="c.hash">
                  <a class="cl-text" :href="c.url" target="_blank" rel="noopener">{{ c.text }}</a>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </article>
    </main>

    <nav v-if="pageCount > 1" class="cl-pager" aria-label="更新日志分页">
      <button class="cl-pg-btn" :disabled="pageIndex === 1" @click="go(pageIndex - 1)">‹ 上一页</button>
      <template v-for="(p, i) in pageNumbers" :key="i">
        <span v-if="p === '…'" class="cl-pg-gap">…</span>
        <button
          v-else
          class="cl-pg-btn cl-pg-num"
          :class="{ active: p === pageIndex }"
          :aria-current="p === pageIndex ? 'page' : undefined"
          @click="go(p)"
        >{{ p }}</button>
      </template>
      <button class="cl-pg-btn" :disabled="pageIndex === pageCount" @click="go(pageIndex + 1)">下一页 ›</button>
      <span class="cl-pg-info">{{ pageIndex }} / {{ pageCount }} 页</span>
    </nav>
  </div>
</template>

<style scoped>
.cl-page { max-width: 1500px; margin: 0 auto; padding: 48px 28px 96px; }

.cl-head { margin-bottom: 40px; }
.cl-eyebrow {
  display: inline-flex; align-items: center; gap: 8px;
  font-size: 11px; letter-spacing: .12em; text-transform: uppercase;
  color: var(--accent); font-weight: 600; margin-bottom: 14px;
}
.cl-eyebrow::before { content: ""; width: 18px; height: 2px; background: var(--accent); border-radius: 2px; }
.cl-head h1 {
  font-size: var(--fs-4xl, 24px); line-height: 1.25; margin: 0 0 12px;
  letter-spacing: -.02em; color: var(--text); font-weight: 600;
}
.cl-lede { color: var(--text-dim); margin: 0; font-size: var(--fs-base, 14px); }
.cl-stats { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 22px; }
.cl-stat {
  display: inline-flex; align-items: baseline; gap: 8px;
  background: var(--bg-elev); border: 1px solid var(--border);
  border-radius: var(--radius-lg, 8px); padding: 7px 12px; font-size: 12px;
}
.cl-stat b { font-family: var(--font-mono, ui-monospace, monospace); font-size: 14px; color: var(--text); }
.cl-stat span { color: var(--text-mute); }
/* 强调色描边跟随三套主题的 --accent，不写死深色电青 */
.cl-stat.latest { border-color: color-mix(in srgb, var(--accent) 35%, transparent); background: var(--accent-dim); }
.cl-stat.latest b { color: var(--accent); }

.cl-timeline { position: relative; padding-left: 34px; }
.cl-timeline::before {
  content: ""; position: absolute; left: 9px; top: 6px; bottom: 0;
  width: 2px; background: linear-gradient(180deg, var(--border-strong), var(--border) 90%);
  border-radius: 2px;
}
.cl-release { position: relative; margin-bottom: 28px; }
.cl-release::before {
  content: ""; position: absolute; left: -30px; top: 14px;
  width: 12px; height: 12px; border-radius: 50%;
  background: var(--bg); border: 2px solid var(--border-strong);
  box-shadow: 0 0 0 4px var(--bg);
}
.cl-release.current::before {
  border-color: var(--accent); background: var(--accent);
  box-shadow: 0 0 0 4px var(--bg), 0 0 14px var(--accent-glow);
}
.cl-card {
  background: var(--bg-elev); border: 1px solid var(--border);
  border-radius: var(--radius-2xl, 12px); overflow: hidden;
}
.cl-release.current .cl-card { border-color: color-mix(in srgb, var(--accent) 28%, transparent); }
.cl-card-head {
  display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
  padding: 16px 20px; border-bottom: 1px solid var(--border);
  background: var(--bg-elev-2);
}
.cl-ver {
  font-family: var(--font-mono, ui-monospace, monospace);
  font-size: 18px; font-weight: 600; letter-spacing: -.01em; color: var(--text);
}
.cl-release.current .cl-ver { color: var(--accent); }
.cl-date { color: var(--text-mute); font-size: 12px; font-family: var(--font-mono, ui-monospace, monospace); }
.cl-latest {
  margin-left: auto; font-size: 10px; font-weight: 700; letter-spacing: .1em;
  color: var(--accent); background: var(--accent-dim);
  border: 1px solid color-mix(in srgb, var(--accent) 30%, transparent); border-radius: 999px; padding: 3px 9px;
}
.cl-card-body { padding: 4px 20px 18px; }
.cl-group { padding-top: 14px; }
.cl-group-title {
  display: flex; align-items: center; gap: 8px;
  font-size: 12px; font-weight: 600; color: var(--text-dim); margin-bottom: 8px;
}
.cl-dot { width: 7px; height: 7px; border-radius: 50%; flex: none; background: var(--text-mute); }
.tone-feature { background: var(--ok); }
.tone-fix { background: var(--err); }
.tone-perf { background: var(--orange, #ffa657); }
.tone-doc { background: var(--blue, #79c0ff); }
.tone-style { background: var(--purple, #bc8cff); }
.tone-refactor { background: var(--warn); }
.tone-ci { background: var(--tag-blue, #4c9af3); }
.tone-build { background: var(--tag-amber, #d29922); }
.tone-tool { background: var(--tag-cyan, #79c0ff); }
.tone-other { background: var(--text-mute); }

.cl-commits { list-style: none; margin: 0; padding: 0 0 0 15px; }
.cl-commits li {
  position: relative; padding: 3px 0 3px 14px; font-size: 13px; color: var(--text-dim);
}
.cl-commits li::before {
  content: ""; position: absolute; left: 0; top: 12px;
  width: 4px; height: 4px; border-radius: 50%; background: var(--border-strong);
}
.cl-text {
  color: var(--text-dim); text-decoration: none;
  border-bottom: 1px dashed transparent; transition: color .18s, border-color .18s;
}
.cl-text:hover { color: var(--accent); border-bottom-color: color-mix(in srgb, var(--accent) 45%, transparent); }

/* 分页控件：与统计条同款 elev 底 + 边框，当前页青色高亮 */
.cl-pager {
  display: flex; flex-wrap: wrap; align-items: center; justify-content: center;
  gap: 7px; margin-top: 34px; padding-top: 26px; border-top: 1px solid var(--border);
}
.cl-pg-btn {
  font-family: var(--font-mono, ui-monospace, monospace);
  font-size: 12px; line-height: 1; color: var(--text-dim);
  background: var(--bg-elev); border: 1px solid var(--border);
  border-radius: var(--radius-lg, 8px); padding: 8px 12px; cursor: pointer;
  transition: color .18s, border-color .18s, background .18s;
}
.cl-pg-btn:hover:not(:disabled):not(.active) {
  color: var(--accent); border-color: color-mix(in srgb, var(--accent) 40%, transparent); background: var(--accent-dim);
}
.cl-pg-btn:disabled { opacity: .4; cursor: not-allowed; }
.cl-pg-num { min-width: 34px; text-align: center; padding: 8px 0; }
.cl-pg-btn.active {
  color: var(--accent); border-color: color-mix(in srgb, var(--accent) 50%, transparent);
  background: var(--accent-dim); font-weight: 600;
}
.cl-pg-gap { color: var(--text-mute); font-family: var(--font-mono, ui-monospace, monospace); font-size: 12px; padding: 0 2px; }
.cl-pg-info {
  margin-left: 8px; color: var(--text-mute); font-size: 11px;
  font-family: var(--font-mono, ui-monospace, monospace);
}

@media (max-width: 560px) {
  .cl-pg-btn { padding: 7px 9px; font-size: 11px; }
  .cl-pg-num { min-width: 30px; padding: 7px 0; }
  .cl-pg-info { margin-left: 2px; width: 100%; text-align: center; }
  .cl-page { padding: 32px 16px 64px; }
  .cl-head h1 { font-size: 22px; }
  .cl-card-head { padding: 13px 15px; }
  .cl-card-body { padding: 2px 15px 14px; }
  .cl-latest { margin-left: 0; }
}
</style>
