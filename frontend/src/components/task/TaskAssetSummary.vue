<script setup lang="ts">
import { computed } from 'vue'

import type { AssetItem } from '../../types/asset'
import type { TaskDetail } from '../../types/task'

const props = defineProps<{
  task: TaskDetail | null
  assets: AssetItem[]
}>()

const primaryAsset = computed(() => props.assets.find((item) => item.assetType === 'video' && item.isPrimary))
const subtitleAsset = computed(() => props.assets.find((item) => item.assetType === 'subtitle'))
const posterAsset = computed(() => props.assets.find((item) => item.assetType === 'poster'))
</script>

<template>
  <el-card shadow="never" class="anime-section-card">
    <template #header>
      <div>
        <p class="kicker">Asset Summary</p>
        <h3>资源识别结果</h3>
      </div>
    </template>
    <div class="summary-grid">
      <div class="summary-item">
        <span>默认主视频</span>
        <strong>{{ task?.primaryVideoName || '未识别' }}</strong>
      </div>
      <div class="summary-item">
        <span>默认字幕</span>
        <strong>{{ task?.defaultSubtitleName || '未识别' }}</strong>
      </div>
      <div class="summary-item">
        <span>封面</span>
        <strong>{{ task?.posterName || '未识别' }}</strong>
      </div>
      <div class="summary-item">
        <span>主资源格式</span>
        <strong>{{ primaryAsset?.outputFormat || '--' }}</strong>
      </div>
      <div class="summary-item">
        <span>分辨率</span>
        <strong>{{ primaryAsset?.resolution || '--' }}</strong>
      </div>
      <div class="summary-item">
        <span>字幕资源</span>
        <strong>{{ subtitleAsset?.title || '--' }}</strong>
      </div>
      <div class="summary-item">
        <span>封面资源</span>
        <strong>{{ posterAsset?.title || '--' }}</strong>
      </div>
      <div class="summary-item break">
        <span>CDN 地址</span>
        <strong class="link-text">{{ primaryAsset?.cdnUrl || '--' }}</strong>
      </div>
    </div>
  </el-card>
</template>

<style scoped>
h3 {
  margin: 0;
  color: var(--anime-title);
}

.kicker {
  margin: 0 0 8px;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.18em;
  color: var(--anime-primary-deep);
}

.summary-grid {
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.summary-item {
  padding: 16px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.55);
  border: 1px solid rgba(15, 23, 42, 0.06);
}

.summary-item span {
  display: block;
  margin-bottom: 8px;
  color: var(--anime-text-soft);
}

.summary-item.break {
  grid-column: 1 / -1;
}

.link-text {
  word-break: break-all;
}

@media (max-width: 768px) {
  .summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>