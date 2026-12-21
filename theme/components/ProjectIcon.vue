<script setup>
import { computed } from 'vue'
import { withBase } from 'vitepress'

// 统一图标渲染：site.js 的 icon 是图片路径就渲染 <img>，否则按 emoji 文本
const props = defineProps({
  icon: { type: String, default: '' },
  size: { type: Number, default: 24 },
})

const isImage = computed(() => /\.(png|svg|jpe?g|webp|gif)$/i.test(props.icon || ''))
// VitePress 部署可能带 base 子路径（如 GitHub Pages），图标路径需带 base
const src = computed(() => withBase(props.icon))
</script>

<template>
  <img v-if="isImage" class="p-icon" :src="src" :width="size" :height="size" alt="" loading="lazy" decoding="async" />
  <span v-else class="p-icon" :style="{ fontSize: size + 'px', lineHeight: 1 }">{{ icon }}</span>
</template>

<style scoped lang="scss">
.p-icon {
  display: inline-block;
  vertical-align: middle;
  object-fit: contain;
}
</style>
