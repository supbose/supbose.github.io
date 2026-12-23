<script setup>
// 详情页布局（设计模版：方案 A · B 布局 · 工业控制台）
// 结构：返回链接 → 通栏 Hero → 三栏（左文档树 / 正文 / 右本页目录）
// 通过 frontmatter `layout: DocLayout` 由 VPContent 按名解析，正文用 <Content/> 渲染，
// 因此不再受 VitePress 默认 VPDoc 的 688/940px 约束与 fixed 侧栏限制。
import { computed } from 'vue'
import { Content, useData, useRoute, withBase } from 'vitepress'
import { projects } from '../data/site.js'
import ProjectHeader from './ProjectHeader.vue'
import DocTree from './DocTree.vue'
import DocToc from './DocToc.vue'
import DocPager from './DocPager.vue'

const { frontmatter } = useData()
const route = useRoute()

// 路径归一：/projects/qsm/ 与 /projects/qsm/index.html 都视为总览
function norm(p) {
  return p.replace(/\.html$/, '').replace(/\/index$/, '/').replace(/\/+$/, '')
}

// 当前项目（路径 /projects/<id>/...），供左文档树与面包屑使用
// id 需剥离 .html：SPA 点击「总览」链接（/projects/<id>，无尾斜杠）时
// VitePress 会把 route.path 归一成 /projects/<id>.html，不剥离则查不到项目、
// 左文档树 v-if 判空不渲染、三栏塌成两栏（正文挤成 210px 窄列）。
const project = computed(() => {
  const m = route.path.match(/^\/projects\/([^/]+)(?:\/|$)/)
  return m ? projects.find((p) => p.id === m[1].replace(/\.html$/, '')) || null : null
})

// 页面种类：overview / client / server / deps ...
const pageKind = computed(() => {
  const seg = route.path.replace(/^\/projects\/[^/]+\/?/, '').replace(/\.html$/, '')
  if (!seg || seg === 'index') return 'overview'
  return seg.replace(/\/$/, '')
})

const isOverview = computed(() => pageKind.value === 'overview')

// 面包屑右侧编号块：QSM · OVERVIEW
const label = computed(() =>
  project.value ? `${project.value.name} · ${pageKind.value.toUpperCase()}` : ''
)

// 返回入口：总览页回首页，子页/依赖页回所属项目总览
const backHref = computed(() =>
  isOverview.value || !project.value ? withBase('/') : withBase(`/projects/${project.value.id}/`)
)
const backText = computed(() =>
  isOverview.value || !project.value ? 'return to index' : `return to ${project.value.fullName}`
)
</script>

<template>
  <div class="doc-page">
    <div class="wrap">
      <a class="back" :href="backHref"><b>//</b> {{ backText }}</a>

      <ProjectHeader :label="label" :compact="!isOverview" />

      <div class="shell">
        <DocTree v-if="project" :project="project" :current="pageKind" />
        <main class="doc-main">
          <Content class="vp-doc" />
          <DocPager />
        </main>
        <DocToc />
      </div>
    </div>
  </div>
</template>

<style scoped lang="scss">
.doc-page {
  padding-top: 4px;
}

/* 版心：加宽到 1500px 居中，两侧 28px 安全距（原 1240px 在宽屏下两侧留白过多） */
.wrap {
  max-width: 1500px;
  margin: 0 auto;
  padding: 0 28px 80px;
  position: relative;
  z-index: 1;
}

/* 返回链接：等宽小字，电青 `//` 前缀 */
.back {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-8);
  margin: var(--sp-22) 0 0;
  font-family: var(--font-mono, "Cascadia Code", Consolas, monospace);
  font-size: var(--fs-xs);
  letter-spacing: 0.06em;
  color: var(--text-mute);
  text-decoration: none;
  transition: color 0.18s;

  b {
    color: var(--accent);
    font-weight: 500;
  }

  &:hover {
    color: var(--text-dim);
  }
}

/* 三栏：左 210 / 正文自适应 / 右 200，间距 30，顶对齐 */
.shell {
  display: grid;
  grid-template-columns: 210px minmax(0, 1fr) 200px;
  gap: var(--sp-30);
  align-items: start;
  margin-top: 26px;
}

.doc-main {
  min-width: 0;
}

/* 1080 以下收起右目录，820 以下改为单列（左树在正文上方） */
@media (max-width: 1080px) {
  .shell {
    grid-template-columns: 200px minmax(0, 1fr);
    gap: var(--sp-26);

    :deep(.doc-toc) {
      display: none;
    }
  }
}
@media (max-width: 820px) {
  .shell {
    grid-template-columns: 1fr;
    gap: var(--sp-18);
  }
  .wrap {
    padding: 0 16px 60px;
  }
}
</style>