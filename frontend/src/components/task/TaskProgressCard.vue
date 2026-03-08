<script setup lang="ts">
defineProps<{
  downloadProgress: number
  uploadProgress: number
  downloadSpeed: number
  downloadedSize: number
  totalSize: number
}>()

function formatSize(value: number) {
  if (!value) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB', 'TB']
  let size = value
  let index = 0
  while (size >= 1024 && index < units.length - 1) {
    size /= 1024
    index += 1
  }
  return `${size.toFixed(index === 0 ? 0 : 1)} ${units[index]}`
}
</script>

<template>
  <el-card shadow="never" class="anime-section-card">
    <div class="progress-grid">
      <section class="progress-panel">
        <p class="panel-kicker">Download</p>
        <h3>下载进度</h3>
        <el-progress :percentage="Number(downloadProgress || 0)" :stroke-width="12" />
        <p class="meta">速度：{{ formatSize(downloadSpeed) }}/s</p>
        <p class="meta">已下载：{{ formatSize(downloadedSize) }} / {{ formatSize(totalSize) }}</p>
      </section>
      <section class="progress-panel">
        <p class="panel-kicker">Upload</p>
        <h3>上传进度</h3>
        <el-progress :percentage="Number(uploadProgress || 0)" :stroke-width="12" status="success" />
        <p class="meta">当前阶段以服务端回写为准。</p>
      </section>
    </div>
  </el-card>
</template>

<style scoped>
.progress-grid {
  display: grid;
  gap: 20px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.progress-panel {
  padding: 22px;
  border-radius: 22px;
  background: rgba(255, 255, 255, 0.52);
  border: 1px solid rgba(206, 171, 187, 0.22);
}

.panel-kicker {
  margin: 0 0 8px;
  color: var(--anime-primary-deep);
  text-transform: uppercase;
  letter-spacing: 0.16em;
  font-size: 12px;
}

h3 {
  margin: 0 0 14px;
  color: var(--anime-title);
}

.meta {
  margin: 10px 0 0;
  color: var(--anime-text-soft);
}

@media (max-width: 768px) {
  .progress-grid {
    grid-template-columns: 1fr;
  }
}
</style>