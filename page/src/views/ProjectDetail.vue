<script setup>
import { RouterLink } from 'vue-router'

defineProps({
  project: {
    type: Object,
    required: true
  }
})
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
        <div class="header-id mono">
          <span class="accent">●</span>
          <span>// {{ project.id || 'project' }}</span>
        </div>
        <h1 class="header-title">{{ project.name }}</h1>
        <p class="header-tagline">{{ project.tagline }}</p>
        <div class="header-tags">
          <span v-for="tag in project.tags" :key="tag" class="tag-chip">{{ tag }}</span>
        </div>
      </header>

      <!-- Meta -->
      <div class="info-meta fade-up">
        <div class="meta-item" v-if="project.platform">
          <div class="meta-label">PLATFORM</div>
          <div class="meta-value">{{ project.platform }}</div>
        </div>
        <div class="meta-item" v-if="project.version">
          <div class="meta-label">VERSION</div>
          <div class="meta-value">{{ project.version }}</div>
        </div>
        <div class="meta-item" v-if="project.type">
          <div class="meta-label">TYPE</div>
          <div class="meta-value">{{ project.type }}</div>
        </div>
        <div class="meta-item" v-if="project.lang">
          <div class="meta-label">STACK</div>
          <div class="meta-value">{{ project.lang }}</div>
        </div>
      </div>

      <slot />

    </div>
  </div>
</template>

<style lang="less" scoped>
.detail-page { padding-top: 12px; }

.detail-header {
  padding: 32px 28px;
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

@media (max-width: 640px) {
  .detail-header { padding: 22px 18px; }
  .header-title { font-size: 1.6em; }
}
</style>
