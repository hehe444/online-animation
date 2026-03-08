<script setup lang="ts">
import { computed } from 'vue'

import type { TaskStatus } from '../../types/task'

const props = defineProps<{
  status: TaskStatus
}>()

const tagType = computed(() => {
  const mapping: Record<TaskStatus, 'info' | 'warning' | 'success' | 'danger' | 'primary'> = {
    pending: 'info',
    downloading: 'primary',
    processing: 'warning',
    uploading: 'primary',
    ready: 'success',
    failed: 'danger',
  }
  return mapping[props.status]
})

const label = computed(() => {
  const mapping: Record<TaskStatus, string> = {
    pending: '等待开始',
    downloading: '下载中',
    processing: '处理中',
    uploading: '上传中',
    ready: '已完成',
    failed: '失败',
  }
  return mapping[props.status]
})
</script>

<template>
  <el-tag class="anime-status-tag" :type="tagType" effect="light">{{ label }}</el-tag>
</template>

<style scoped>
.anime-status-tag {
  min-width: 72px;
  justify-content: center;
  font-weight: 700;
  letter-spacing: 0.03em;
}
</style>