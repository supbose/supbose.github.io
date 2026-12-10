<script setup>
// 左栏文档树（模版 .sidebar）：卡片头 // DOC TREE + 当前项目分组 + 子页 + 第三方依赖 + BUILD 版本
// 数据源与 config.mjs 生成侧边栏一致：projects.js 的 subprojects + /deps.html
import { computed } from 'vue'
import { withBase } from 'vitepress'

const props = defineProps({
  project: { type: Object, required: true },
  // 当前页种类：overview / client / server / deps ...
  current: { type: String, default: 'overview' },
})

// 子页 path（/projects/qsm/client.html）→ 页种类（client）
function kindOf(path) {
  const seg = String(path).split('/').pop() || ''
  return seg.replace(/\.html$/, '') || 'index'
}

const items = computed(() => [
  { kind: 'overview', name: '总览', href: withBase(`/projects/${props.project.id}/`) },
  ...(props.project.subprojects || []).map((s) => ({
    kind: kindOf(s.path),
    name: s.name,
    href: withBase(s.path),
  })),
])

const deps = computed(() => ({
  kind: 'deps',
  name: '第三方依赖',
  href: withBase(`/projects/${props.project.id}/deps.html`),
}))
</script>

<template>
  <aside class="sidebar">
    <div class="sb-head"><span>// DOC TREE</span><b>{{ project.name }}</b></div>

    <div class="sb-group"><span class="cv">▾</span> {{ project.fullName }}</div>
    <ul class="sb-list">
      <li v-for="it in items" :key="it.href">
        <a :href="it.href" :class="{ active: current === it.kind }">{{ it.name }}</a>
      </li>
      <li>
        <a :href="deps.href" :class="{ active: current === 'deps' }">
          {{ deps.name }}<span class="v">DOC</span>
        </a>
      </li>
    </ul>

    <div class="sb-foot"><span>BUILD</span><b>{{ project.version || '—' }}</b></div>
  </aside>
</template>

<style scoped lang="scss">
.sidebar {
  position: sticky;
  top: calc(var(--vp-nav-height, 64px) + 20px);
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  overflow: hidden;
}

.sb-head {
  padding: var(--sp-14) 16px;
  border-bottom: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  gap: var(--sp-8);
  font-family: var(--font-mono, "Cascadia Code", Consolas, monospace);
  font-size: var(--fs-3xs);
  letter-spacing: 0.14em;
  color: var(--text-mute);

  b {
    color: var(--accent);
    font-weight: 500;
  }
}

.sb-group {
  padding: var(--sp-14) 12px 8px;
  display: flex;
  align-items: center;
  gap: var(--sp-8);
  font-size: var(--fs-sm);
  color: var(--text-dim);
  min-height: 20px;

  .cv {
    font-family: var(--font-mono, "Cascadia Code", Consolas, monospace);
    color: var(--accent);
    font-size: var(--fs-3xs);
  }
}

.sb-list {
  list-style: none;
  margin: 0;
  padding: 0 8px 12px;

  li {
    padding: 0;
    margin: 0;

    /* 菱形节点（覆盖全局 ul>li::before 的 ›） */
    &::before {
      content: none;
    }
  }

  a {
    display: flex;
    align-items: center;
    gap: var(--sp-9);
    padding: var(--sp-8) 10px;
    border: 1px solid transparent;
    border-radius: var(--radius);
    font-size: var(--fs-sm-2);
    color: var(--text-dim);
    text-decoration: none;
    transition: background 0.18s, color 0.18s, border-color 0.18s;

    &::before {
      content: "";
      width: 5px;
      height: 5px;
      flex: none;
      border: 1px solid var(--text-mute);
      transform: rotate(45deg);
    }

    &:hover {
      background: var(--bg-hover);
      color: var(--text);
    }

    &.active {
      background: var(--accent-dim);
      border-color: var(--border-strong);
      color: var(--accent);

      &::before {
        background: var(--accent);
        border-color: var(--accent);
      }

      /* P1：mute 压 accent-dim 在深色仅 4.06，激活项角标跟随 accent（≥4.81） */
      .v {
        color: var(--accent);
      }
    }

    .v {
      margin-left: auto;
      font-family: var(--font-mono, "Cascadia Code", Consolas, monospace);
      font-size: var(--fs-3xs);
      color: var(--text-mute);
    }
  }
}

.sb-foot {
  border-top: 1px solid var(--border);
  padding: var(--sp-12) 16px;
  display: flex;
  justify-content: space-between;
  font-family: var(--font-mono, "Cascadia Code", Consolas, monospace);
  font-size: var(--fs-3xs);
  color: var(--text-mute);

  b {
    color: var(--accent);
    font-weight: 500;
  }
}

/* 窄屏：卡片不再吸附，条目横排换行（模版 @820 行为） */
@media (max-width: 820px) {
  .sidebar {
    position: static;
  }
  .sb-list {
    display: flex;
    flex-wrap: wrap;
    gap: var(--sp-4);

    a {
      padding: var(--sp-6) 12px;
    }
  }
}
</style>