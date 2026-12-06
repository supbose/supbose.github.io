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
      <RouterLink to="/" class="back-link">
        <span>←</span>
        <span>返回项目列表</span>
      </RouterLink>

      <header class="detail-header">
        <div class="header-icon" :style="{ background: project.iconBg }">{{ project.icon }}</div>
        <div class="header-info">
          <h1>{{ project.name }}</h1>
          <p class="tagline">{{ project.tagline }}</p>
          <div class="tags">
            <span v-for="tag in project.tags" :key="tag" class="tag primary">{{ tag }}</span>
          </div>
        </div>
      </header>

      <div class="info-grid">
        <div class="info-item" v-if="project.platform">
          <div class="label">适用平台</div>
          <div class="value">{{ project.platform }}</div>
        </div>
        <div class="info-item" v-if="project.version">
          <div class="label">当前版本</div>
          <div class="value">{{ project.version }}</div>
        </div>
        <div class="info-item" v-if="project.type">
          <div class="label">项目类型</div>
          <div class="value">{{ project.type }}</div>
        </div>
        <div class="info-item" v-if="project.lang">
          <div class="label">开发语言</div>
          <div class="value">{{ project.lang }}</div>
        </div>
      </div>

      <slot />
    </div>

    <footer class="page-footer">
      <RouterLink to="/">← 浏览更多项目</RouterLink>
    </footer>
  </div>
</template>

<style lang="less" scoped>
.detail-page {
  min-height: 100vh;
  background: var(--bg);
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 28px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  margin-bottom: 24px;
}

.header-icon {
  width: 64px;
  height: 64px;
  border-radius: var(--radius);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  flex-shrink: 0;
}

.header-info {
  flex: 1;
  min-width: 0;

  h1 {
    margin: 0 0 6px 0;
    font-size: 1.6em;
  }

  .tagline {
    margin: 0 0 10px 0;
    color: var(--text-dim);
    font-size: 15px;
  }
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.page-footer {
  max-width: 960px;
  margin: 40px auto 0;
  padding: 24px;
  border-top: 1px solid var(--border);
  text-align: center;

  a {
    color: var(--text-dim);
    font-size: 14px;

    &:hover {
      color: var(--primary);
    }
  }
}

@media (max-width: 640px) {
  .detail-header {
    flex-direction: column;
    align-items: flex-start;
    padding: 20px;
  }

  .header-info h1 {
    font-size: 1.4em;
  }
}
</style>
