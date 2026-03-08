<script setup lang="ts">
import { computed } from 'vue'

import TaskStatusTag from './TaskStatusTag.vue'
import type { TaskListItem } from '../../types/task'

const props = defineProps<{
  items: TaskListItem[]
  loading?: boolean
}>()

const emit = defineEmits<{
  view: [taskId: string]
  play: [assetId: string]
  retry: [taskId: string]
  'sync-download': [taskId: string]
  delete: [taskId: string]
}>()

const retryLabels = computed(() => {
  const mapping = new Map<string, string>()
  props.items.forEach((item) => {
    if (item.errorStage === 'processing') {
      mapping.set(item.id, '重试处理')
      return
    }
    if (item.errorStage === 'uploading') {
      mapping.set(item.id, '重试上传')
      return
    }
    mapping.set(item.id, '重试')
  })
  return mapping
})
</script>

<template>
  <el-table class="task-table" :data="items" :loading="loading" border stripe>
    <el-table-column label="名称" min-width="240">
      <template #default="scope">
        <div class="name-cell">
          <strong>{{ scope.row.taskName }}</strong>
          <span>{{ scope.row.currentStage || '等待开始' }}</span>
        </div>
      </template>
    </el-table-column>
    <el-table-column label="状态" width="110">
      <template #default="scope">
        <TaskStatusTag :status="scope.row.status" />
      </template>
    </el-table-column>
    <el-table-column prop="fileCount" label="文件数" width="90" />
    <el-table-column label="下载进度" min-width="180">
      <template #default="scope">
        <el-progress :percentage="Number(scope.row.downloadProgress || 0)" :stroke-width="10" />
      </template>
    </el-table-column>
    <el-table-column label="上传进度" min-width="180">
      <template #default="scope">
        <el-progress :percentage="Number(scope.row.uploadProgress || 0)" :stroke-width="10" status="success" />
      </template>
    </el-table-column>
    <el-table-column label="更新时间" min-width="180">
      <template #default="scope">
        <span class="updated-at">{{ scope.row.updatedAt }}</span>
      </template>
    </el-table-column>
    <el-table-column label="操作" width="280" fixed="right">
      <template #default="scope">
        <el-space class="action-group">
          <el-button text type="primary" class="action-button" @click="emit('view', scope.row.id)">详情</el-button>
          <el-button v-if="scope.row.status === 'ready' && scope.row.primaryAssetId" text type="success" class="action-button" @click="emit('play', scope.row.primaryAssetId)">播放</el-button>
          <el-button v-if="['pending', 'downloading'].includes(scope.row.status)" text type="info" class="action-button" @click="emit('sync-download', scope.row.id)">同步下载</el-button>
          <el-button v-if="scope.row.status === 'failed'" text type="warning" class="action-button" @click="emit('retry', scope.row.id)">{{ retryLabels.get(scope.row.id) || '重试' }}</el-button>
          <el-button text type="danger" class="action-button" @click="emit('delete', scope.row.id)">移除</el-button>
        </el-space>
      </template>
    </el-table-column>
  </el-table>
</template>

<style scoped>
.name-cell {
  display: grid;
  gap: 6px;
}

.name-cell strong {
  color: var(--anime-title);
}

.name-cell span,
.updated-at {
  color: var(--anime-text-soft);
  font-size: 13px;
}

.action-group {
  gap: 4px;
}

.action-button {
  padding-inline: 8px;
}
</style>