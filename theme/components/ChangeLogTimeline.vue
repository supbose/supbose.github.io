<script setup>
// 更新日志时间轴：数据由 config.mjs 构建期解析根 CHANGELOG.md 注入 frontmatter，
// 组件只负责渲染。最新版本节点高亮，每个版本内按提交类型分组、彩色圆点区分。
import { useData } from 'vitepress'
import { computed } from 'vue'

const { page } = useData()
const releases = computed(() => page.value.frontmatter.changelog || [])
const currentVersion = computed(() => releases.value[0]?.version || '')
const total = computed(() => releases.value.length)
const lastDate = computed(() => releases.value[0]?.date || '')
</script>

<template>
  <div class="cl-page">
    <header class="cl-head">
      <div class="cl-eyebrow">Project Log</div>
      <h1>更新日志</h1>
      <p class="cl-lede">记录站点与文档的版本演进。点击任意提交的短哈希可跳转至对应的代码变更。</p>
      <div class="cl-stats">
        <div class="cl-stat latest"><b>v{{ currentVersion }}</b><span>当前版本</span></div>
        <div class="cl-stat"><b>{{ total }}</b><span>个版本</span></div>
        <div class="cl-stat"><b>{{ lastDate }}</b><span>最近更新</span></div>
      </div>
    </header>

    <main class="cl-timeline">
      <article
        v-for="(rel, i) in releases"
        :key="rel.version"
        class="cl-release"
        :class="{ current: i === 0 }"
      >
        <div class="cl-card">
          <div class="cl-card-head">
            <span class="cl-ver">{{ rel.version }}</span>
            <span class="cl-date">{{ rel.date }}</span>
            <span v-if="i === 0" class="cl-latest">LATEST</span>
          </div>
          <div class="cl-card-body">
            <div v-for="g in rel.groups" :key="g.name" class="cl-group">
              <div class="cl-group-title">
                <span class="cl-dot" :class="'tone-' + g.tone"></span>{{ g.name }}
              </div>
              <ul class="cl-commits">
                <li v-for="c in g.commits" :key="c.hash">
                  <a class="cl-hash" :href="c.url" target="_blank" rel="noopener">{{ c.hash }}</a>
                  <span class="cl-text">{{ c.text }}</span>
                  <span v-if="c.files" class="cl-files">{{ c.files }}</span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </article>
    </main>
  </div>
</template>

<style scoped>
.cl-page { max-width: 880px; margin: 0 auto; padding: 48px 24px 96px; }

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
.cl-stat.latest { border-color: rgba(53,168,189,.35); background: var(--accent-dim); }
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
.cl-release.current .cl-card { border-color: rgba(53,168,189,.28); }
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
  border: 1px solid rgba(53,168,189,.3); border-radius: 999px; padding: 3px 9px;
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
.cl-hash {
  font-family: var(--font-mono, ui-monospace, monospace); font-size: 12px;
  color: var(--accent); text-decoration: none; margin-right: 7px;
}
.cl-hash:hover { color: var(--accent-hover); text-decoration: underline; }
.cl-files { color: var(--text-mute); font-size: 11px; font-family: var(--font-mono, ui-monospace, monospace); margin-left: 6px; }

@media (max-width: 560px) {
  .cl-page { padding: 32px 16px 64px; }
  .cl-head h1 { font-size: 22px; }
  .cl-card-head { padding: 13px 15px; }
  .cl-card-body { padding: 2px 15px 14px; }
  .cl-latest { margin-left: 0; }
}
</style>
