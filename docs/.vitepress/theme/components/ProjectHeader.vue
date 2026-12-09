<script setup>
// 阶段3：由 src/views/ProjectDetail.vue 的外壳迁移而来。
// 原版按路由 id 从 site.js 取字段；VitePress 下改读当前页 frontmatter。
import { computed } from 'vue'
import { useData, withBase } from 'vitepress'

const { frontmatter } = useData()

const fm = computed(() => frontmatter.value || {})
const title = computed(() => fm.value.title || fm.value.name || 'project')
const tagline = computed(() => fm.value.tagline || '')
const tags = computed(() => fm.value.tags || [])
const icon = computed(() => fm.value.icon || '')
const iconBg = computed(() => fm.value.iconBg || 'var(--bg)')
const iconIsImage = computed(() => /\.(png|svg|jpe?g|webp|gif)$/i.test(icon.value))
const version = computed(() => fm.value.version || '')
const platform = computed(() => fm.value.platform || '')
const type = computed(() => fm.value.type || '')
const stack = computed(() => fm.value.stack || fm.value.lang || '')
const github = computed(() => fm.value.github || '')
const download = computed(() => fm.value.download || '')
const website = computed(() => fm.value.website || '')
const hasLinks = computed(() => !!(download.value || github.value || website.value))
</script>

<template>
  <div class="detail-page">
    <div class="page-container">
      <!-- Back link -->
      <a :href="withBase('/')" class="back-link">
        <span>//</span>
        <span>return to index</span>
      </a>

      <!-- Header -->
      <header class="detail-header fade-up">
        <div class="header-main">
          <div class="header-icon" :style="{ background: iconBg }">
            <img v-if="iconIsImage" class="icon-img" :src="withBase(icon)" :alt="title" />
            <span v-else class="icon-glyph">{{ icon }}</span>
          </div>
          <div class="header-info">
            <div class="header-id mono">
              <span class="accent">●</span>
              <span>// {{ title }}</span>
            </div>
            <h1 class="header-title">{{ title }}</h1>
            <p class="header-tagline">{{ tagline }}</p>
            <div class="header-tags">
              <span v-for="tag in tags" :key="tag" class="tag-chip">{{ tag }}</span>
            </div>
          </div>
          <div v-if="hasLinks" class="header-links">
            <a v-if="download" class="link-btn primary" :href="download" target="_blank" rel="noopener">
              <span>↓</span> 下载应用
            </a>
            <a v-if="github" class="link-btn" :href="github" target="_blank" rel="noopener">
              <span>⌥</span> 源码仓库
            </a>
            <a v-if="website" class="link-btn" :href="website" target="_blank" rel="noopener">
              <span>◉</span> 官方网站
            </a>
          </div>
        </div>

        <!-- 底部元数据条 -->
        <div class="header-meta">
          <div class="meta-cell" v-if="platform">
            <div class="meta-label mono">PLATFORM</div>
            <div class="meta-value mono">{{ platform }}</div>
          </div>
          <div class="meta-cell" v-if="version">
            <div class="meta-label mono">VERSION</div>
            <div class="meta-value mono">{{ version }}</div>
          </div>
          <div class="meta-cell" v-if="type">
            <div class="meta-label mono">TYPE</div>
            <div class="meta-value mono">{{ type }}</div>
          </div>
          <div class="meta-cell" v-if="stack">
            <div class="meta-label mono">STACK</div>
            <div class="meta-value mono">{{ stack }}</div>
          </div>
        </div>
      </header>

      <slot />
    </div>
  </div>
</template>

<style scoped>
.detail-page {
  padding-top: 12px;
}

.detail-header {
  padding: 28px;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  margin-bottom: 24px;
  position: relative;
  overflow: hidden;
}
/* 左上电青角标 */
.detail-header::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  width: 32px;
  height: 2px;
  background: var(--accent);
}
.detail-header::after {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  width: 2px;
  height: 32px;
  background: var(--accent);
}

.header-main {
  display: flex;
  align-items: flex-start;
  gap: 20px;
}

.header-icon {
  width: 64px;
  height: 64px;
  flex: none;
  align-self: center;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--border);
  border-radius: 12px;
  position: relative;
}
.header-icon::before {
  content: "";
  position: absolute;
  top: -1px;
  left: -1px;
  width: 18px;
  height: 2px;
  background: var(--accent);
}
.header-icon::after {
  content: "";
  position: absolute;
  top: -1px;
  left: -1px;
  width: 2px;
  height: 18px;
  background: var(--accent);
}
.header-icon .icon-glyph {
  font-size: 32px;
  line-height: 1;
}
.header-icon .icon-img {
  width: 40px;
  height: 40px;
  object-fit: contain;
  display: block;
}

.header-info {
  flex: 1;
  min-width: 0;
}

.header-id {
  font-size: 11px;
  color: var(--text-mute);
  letter-spacing: 0.08em;
  margin-bottom: 10px;
}
.header-id .accent {
  color: var(--accent);
  margin-right: 6px;
}

.header-title {
  font-size: 2em;
  font-weight: 700;
  letter-spacing: -0.02em;
  margin: 0 0 10px 0;
  line-height: 1.15;
}

.header-tagline {
  font-size: 14px;
  color: var(--text-dim);
  line-height: 1.6;
  margin-bottom: 14px;
}

.header-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

/* 右上按钮列（下载优先） */
.header-links {
  flex: none;
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 8px;
  margin-top: 4px;
}

.link-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px 16px;
  font-size: 13px;
  font-family: "Cascadia Code", Consolas, monospace;
  color: var(--text-dim);
  text-decoration: none;
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  white-space: nowrap;
  transition: color 0.18s, border-color 0.18s, background 0.18s;
}
.link-btn:hover {
  color: var(--accent);
  border-color: var(--accent);
  background: rgba(34, 211, 238, 0.06);
}
.link-btn.primary {
  color: var(--bg);
  background: var(--accent);
  border-color: var(--accent);
  font-weight: 600;
}
.link-btn.primary:hover {
  filter: brightness(1.1);
  color: var(--bg);
}

/* 底部元数据条 */
.header-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 28px;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}
.meta-cell .meta-label {
  font-size: 10px;
  color: var(--text-mute);
  letter-spacing: 0.1em;
  margin-bottom: 6px;
}
.meta-cell .meta-value {
  font-size: 12px;
  color: var(--text);
}

@media (max-width: 640px) {
  .detail-header {
    padding: 22px 18px;
  }
  .header-title {
    font-size: 1.6em;
  }
  .header-main {
    flex-wrap: wrap;
  }
  .header-links {
    flex-direction: row;
    flex-wrap: wrap;
    width: 100%;
  }
}
</style>
