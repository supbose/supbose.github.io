<script setup>
// 左栏文档树（模版 .sidebar）：卡片头 // DOC TREE + 当前项目分组 + 子页 + 第三方依赖 + BUILD 版本
// 数据源：config.mjs 构建期扫描注入的 theme.projectDocs（支持多目录分组）；
// 未扫描到时回退 projects.js 的 subprojects，兼容老项目。
import { computed, reactive } from 'vue'
import { useData, withBase } from 'vitepress'

const props = defineProps({
  project: { type: Object, required: true },
  // 当前页种类：overview / client / server / deps ...
  current: { type: String, default: 'overview' },
})

const { theme, page } = useData()

// 子页 path（/projects/qsm/client.html）→ 页种类（client）
function kindOf(path) {
  const seg = String(path).split('/').pop() || ''
  return seg.replace(/\.html$/, '') || 'index'
}

// 当前文章绝对路径（去 .html），用于多目录页的精确高亮。
// 用 page.relativePath 推导：SSR/客户端都稳定存在（形如 projects/navpanel/guide/01-x.md）
const currentPath = computed(() => {
  const rel = String(page.value?.relativePath || '')
  return rel ? '/' + rel.replace(/\.md$/, '') : ''
})

// 保留真实 .html 与目录尾斜杠：cleanUrls:false 下三个静态站只认实际产物路径，
// 去掉扩展名会让「新标签打开 / 复制链接 / 搜索引擎抓取」直接 404（SPA 内置跳转才掩盖了这个问题）。
function toLink(href) {
  return withBase(href)
}
// 仅用于高亮比较的路径归一（不影响 href）
function normPath(p) {
  return String(p || '').replace(/\.html$/, '').replace(/\/+$/, '')
}

// 扫描得到的项目文档数据：优先读 transformPageData 按页注入的 frontmatter
// （瘦身后每页只带当前项目子集），回退旧 theme.projectDocs 以兼容缓存/外部调用。
const scanned = computed(() =>
  page.value?.frontmatter?.projectDoc || (theme.value?.projectDocs || {})[props.project.id] || null
)

// 顶层子页（扫描优先，回退 subprojects）
const topItems = computed(() => {
  if (scanned.value && scanned.value.top.length) {
    return scanned.value.top.map((it) => ({ ...it, path: toLink(it.href) }))
  }
  return (props.project.subprojects || []).map((s) => ({
    name: s.name,
    path: toLink(s.path.endsWith('/') ? s.path : s.path.replace(/\.html$/, '') + '.html'),
  }))
})

// 一级子目录分组（使用指南 / 参考手册 / 部署运维 / 开发维护 …）
const groups = computed(() =>
  (scanned.value?.groups || []).map((g) => ({
    key: g.key || g.name,
    name: g.name,
    items: g.items.map((it) => ({ ...it, path: toLink(it.href) })),
  }))
)

const overviewPath = computed(() => toLink(`/projects/${props.project.id}/`))

const deps = computed(() => ({
  name: '第三方依赖',
  path: toLink(`/projects/${props.project.id}/deps.html`),
}))

function isActive(item) {
  return !!currentPath.value && normPath(currentPath.value) === normPath(item.path)
}

// 分组折叠：默认全部折叠；仅当前文章所在分组自动展开，保证高亮项可见。
// 用户手动点过之后以手动状态为准（用 key 记录，切项目/重载互不干扰）。
const toggled = reactive({})

function groupHasCurrent(g) {
  return g.items.some((it) => isActive(it))
}

function isGroupOpen(g) {
  // 必须用 `in`：它会触发 Vue 的 has 依赖收集；hasOwnProperty 是原生调用，
  // 不会建立追踪，点击新增 key 时组件不会重渲染（表现为「点了没反应」）。
  return g.key in toggled ? toggled[g.key] : groupHasCurrent(g)
}

function toggleGroup(g) {
  toggled[g.key] = !isGroupOpen(g)
}
</script>

<template>
  <aside class="sidebar">
    <div class="sb-head"><span>// DOC TREE</span><b>{{ project.name }}</b></div>

    <div class="sb-group"><span class="cv">▾</span> {{ project.fullName }}</div>
    <ul class="sb-list">
      <li>
        <a :href="overviewPath" :class="{ active: current === 'overview' }">总览</a>
      </li>
      <li v-for="it in topItems" :key="it.path">
        <a :href="it.path" :class="{ active: current === kindOf(it.path) || isActive(it) }">{{ it.name }}</a>
      </li>
      <li v-for="g in groups" :key="g.key" class="sb-section">
        <button
          class="sb-section-t"
          type="button"
          :aria-expanded="isGroupOpen(g)"
          @click="toggleGroup(g)"
        >
          <span class="cv">{{ isGroupOpen(g) ? '▾' : '▸' }}</span>{{ g.name }}
          <span class="n">{{ String(g.items.length).padStart(2, '0') }}</span>
        </button>
        <div v-show="isGroupOpen(g)" class="sb-section-items">
          <a
            v-for="it in g.items"
            :key="it.path"
            :href="it.path"
            :class="{ active: isActive(it) }"
          >{{ it.name }}</a>
        </div>
      </li>
      <li>
        <a :href="deps.path" :class="{ active: current === 'deps' }">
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

  /* 一级子目录分组：组标题 + 组内文章（次级缩进） */
  .sb-section {
    margin-top: 6px;
  }

  .sb-section-t {
    display: flex;
    align-items: center;
    gap: 6px;
    width: 100%;
    padding: var(--sp-8) 10px 4px;
    background: none;
    border: 0;
    border-bottom: 1px dashed var(--border);
    margin-bottom: 2px;
    font-family: var(--font-mono, "Cascadia Code", Consolas, monospace);
    font-size: var(--fs-3xs);
    letter-spacing: 0.12em;
    color: var(--text-mute);
    text-align: left;
    cursor: pointer;

    &:hover {
      color: var(--accent);
    }

    .cv {
      width: 10px;
      flex: none;
      color: var(--accent);
      letter-spacing: 0;
    }

    .n {
      margin-left: auto;
      letter-spacing: 0;
    }
  }

  .sb-section-items a {
    padding-left: 26px;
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

    .sb-section {
      flex: 0 0 100%;

      .sb-section-items {
        display: flex;
        flex-wrap: wrap;
        gap: var(--sp-4);
      }

      a {
        padding-left: 12px;
      }
    }
  }
}
</style>