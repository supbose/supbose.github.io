<script setup>
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { projects } from '../config/site'

const props = defineProps({
  project: {
    type: Object,
    required: true
  }
})

const route = useRoute()
// 路由路径即项目 id：/qsm → qsm，从 config/site 读取链接与版本
const cfg = computed(() => projects.find(p => p.id === route.path.slice(1)) || {})
const links = cfg
// 配置里的版本号优先于页面写死的值
const version = computed(() => cfg.value.version || props.project.version)
// 图标优先读 site.js 配置，留空则回退页面定义
const icon = computed(() => cfg.value.icon || props.project.icon)
// 图片路径（png/svg/jpg/webp/gif）渲染 <img>，否则按 emoji 文本渲染
const iconIsImage = computed(() => /\.(png|svg|jpe?g|webp|gif)$/i.test(icon.value || ''))
</script>

<template>
  <div class="detail-page">
    <div class="page-container">

      <!-- Back link -->
      <RouterLink to="/" class="back-link">
        <span>//</span>
        <span>return to index</span>
      </RouterLink>

      <!-- Header -->
      <header class="detail-header fade-up">
        <div class="header-main">
          <div class="header-icon">
            <img v-if="iconIsImage" class="icon-img" :src="icon" :alt="project.name" />
            <span v-else class="icon-glyph">{{ icon }}</span>
          </div>
          <div class="header-info">
            <div class="header-id mono">
              <span class="accent">●</span>
              <span>// {{ project.id || 'project' }}</span>
            </div>
            <h1 class="header-title">{{ project.name }}</h1>
            <p class="header-tagline">{{ project.tagline }}</p>
            <div class="header-tags">
              <span v-for="tag in project.tags" :key="tag" class="tag-chip">{{ tag }}</span>
            </div>
          </div>
          <div v-if="links.github || links.download || links.website" class="header-links">
            <a v-if="links.download" class="link-btn primary" :href="links.download" target="_blank" rel="noopener">
              <span>↓</span> 下载应用
            </a>
            <a v-if="links.github" class="link-btn" :href="links.github" target="_blank" rel="noopener">
              <span>⌥</span> 源码仓库
            </a>
            <a v-if="links.website" class="link-btn" :href="links.website" target="_blank" rel="noopener">
              <span>◉</span> 官方网站
            </a>
          </div>
        </div>

        <!-- 底部元数据条 -->
        <div class="header-meta">
          <div class="meta-cell" v-if="project.platform">
            <div class="meta-label mono">PLATFORM</div>
            <div class="meta-value mono">{{ project.platform }}</div>
          </div>
          <div class="meta-cell" v-if="version">
            <div class="meta-label mono">VERSION</div>
            <div class="meta-value mono">{{ version }}</div>
          </div>
          <div class="meta-cell" v-if="project.type">
            <div class="meta-label mono">TYPE</div>
            <div class="meta-value mono">{{ project.type }}</div>
          </div>
          <div class="meta-cell" v-if="project.lang">
            <div class="meta-label mono">STACK</div>
            <div class="meta-value mono">{{ project.lang }}</div>
          </div>
        </div>
      </header>

      <slot />

    </div>
  </div>
</template>

<style lang="less" scoped>
.detail-page { padding-top: 12px; }

.detail-header {
  padding: 28px;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  margin-bottom: 24px;
  position: relative;
  overflow: hidden;

  // 左上电青角标
  &::before {
    content: "";
    position: absolute;
    top: 0; left: 0;
    width: 32px; height: 2px;
    background: var(--accent);
  }

  &::after {
    content: "";
    position: absolute;
    top: 0; left: 0;
    width: 2px; height: 32px;
    background: var(--accent);
  }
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
  background: v-bind('project.iconBg || "var(--bg)"');
  border: 1px solid var(--border);
  border-radius: 12px;
  position: relative;

  // 图标块自身的电青 L 角标
  &::before {
    content: "";
    position: absolute;
    top: -1px; left: -1px;
    width: 18px; height: 2px;
    background: var(--accent);
  }

  &::after {
    content: "";
    position: absolute;
    top: -1px; left: -1px;
    width: 2px; height: 18px;
    background: var(--accent);
  }

  .icon-glyph { font-size: 32px; line-height: 1; }

  // 图片图标：png / svg 等，撑满图标砖内区
  .icon-img {
    width: 40px;
    height: 40px;
    object-fit: contain;
    display: block;
  }
}

.header-info { flex: 1; min-width: 0; }

.header-id {
  font-size: 11px;
  color: var(--text-mute);
  letter-spacing: 0.08em;
  margin-bottom: 10px;

  .accent { color: var(--accent); margin-right: 6px; }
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

// 右上按钮列（下载优先）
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
  font-family: var(--font-mono, monospace);
  color: var(--text-dim);
  text-decoration: none;
  border: 1px solid var(--border-strong, var(--border));
  border-radius: var(--radius-sm);
  white-space: nowrap;
  transition: color .18s, border-color .18s, background .18s;

  &:hover {
    color: var(--accent);
    border-color: var(--accent);
    background: rgba(34, 211, 238, 0.06);
  }

  &.primary {
    color: var(--bg);
    background: var(--accent);
    border-color: var(--accent);
    font-weight: 600;

    &:hover {
      filter: brightness(1.1);
      color: var(--bg);
    }
  }
}

// 底部元数据条
.header-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 28px;
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--border);
}

.meta-cell {
  .meta-label {
    font-size: 10px;
    color: var(--text-mute);
    letter-spacing: 0.1em;
    margin-bottom: 6px;
  }

  .meta-value {
    font-size: 12px;
    color: var(--text);
  }
}

@media (max-width: 640px) {
  .detail-header { padding: 22px 18px; }
  .header-title { font-size: 1.6em; }
  .header-main { flex-wrap: wrap; }
  .header-links {
    flex-direction: row;
    flex-wrap: wrap;
    width: 100%;
  }
}
</style>
