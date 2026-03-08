<script setup lang="ts">
defineProps<{
  videoUrl: string
  subtitleUrl?: string | null
  posterUrl?: string | null
}>()
</script>

<template>
  <el-card shadow="never" class="video-shell">
    <video class="video-player" controls :poster="posterUrl || undefined">
      <source :src="videoUrl" type="video/mp4" />
      <track v-if="subtitleUrl" :src="subtitleUrl" kind="subtitles" srclang="zh" label="默认字幕" default />
    </video>
  </el-card>
</template>

<style scoped>
.video-shell {
  background: linear-gradient(180deg, rgba(42, 28, 54, 0.95), rgba(24, 18, 35, 0.92));
}

.video-player {
  width: 100%;
  max-height: 70vh;
  border-radius: 18px;
  background: #0f172a;
  box-shadow: 0 24px 48px rgba(9, 6, 16, 0.4);
}
</style>