<script setup lang="ts">
import { ElMessage, ElMessageBox } from 'element-plus'
import { computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'

import TaskCreateForm from '../components/task/TaskCreateForm.vue'
import TaskTable from '../components/task/TaskTable.vue'
import { useProgressStore } from '../stores/progress'
import { useTaskStore } from '../stores/task'

const router = useRouter()
const taskStore = useTaskStore()
const progressStore = useProgressStore()

const statusRank: Record<string, number> = {
  pending: 0,
  downloading: 1,
  processing: 2,
  uploading: 3,
  ready: 4,
  failed: 5,
}

function mergeTaskWithProgress<T extends { id: string; status: string; currentStage: string; downloadProgress: number; uploadProgress: number }>(item: T) {
  const progress = progressStore.updates[item.id]
  if (!progress) {
    return item
  }
  if ((statusRank[progress.status] ?? -1) < (statusRank[item.status] ?? -1)) {
    return item
  }
  return {
    ...item,
    status: progress.status,
    currentStage: progress.currentStage,
    downloadProgress: progress.downloadProgress,
    uploadProgress: progress.uploadProgress,
  }
}

const recentTasks = computed(() =>
  taskStore.recentTasks.map((item) => mergeTaskWithProgress(item)),
)

async function refreshRecentTasks() {
  try {
    await taskStore.fetchRecentTasks()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载最近任务失败')
  }
}

async function handleSubmit(payload: { taskName: string; magnetUrl: string }) {
  if (!payload.taskName.trim()) {
    ElMessage.error('请输入任务名称')
    return
  }
  if (!payload.magnetUrl.startsWith('magnet:?')) {
    ElMessage.error('请输入有效的磁力链接')
    return
  }
  const task = await taskStore.createNewTask(payload)
  ElMessage.success('任务创建成功')
  router.push({ name: 'task-detail', params: { taskId: task.id } })
}

async function handleRetry(taskId: string) {
  try {
    await taskStore.retryFailedTask(taskId)
    ElMessage.success('任务已进入重试队列')
    await taskStore.fetchRecentTasks()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '任务重试失败')
  }
}

async function handleSyncDownload(taskId: string) {
  try {
    await taskStore.syncTaskDownloadStatus(taskId)
    ElMessage.success('已向 qBittorrent 重新拉取下载状态')
    await taskStore.fetchRecentTasks()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '同步下载状态失败')
  }
}

async function handleDelete(taskId: string) {
  try {
    await ElMessageBox.confirm('将删除该任务的数据库记录，以及项目下载目录/输出目录下的相关本地文件。是否继续？', '确认移除任务', {
      type: 'warning',
      confirmButtonText: '确认移除',
      cancelButtonText: '取消',
    })
    await taskStore.removeTask(taskId)
    ElMessage.success('任务已移除')
  } catch (error) {
    if (error === 'cancel' || error === 'close') {
      return
    }
    ElMessage.error(error instanceof Error ? error.message : '移除任务失败')
  }
}

function handleView(taskId: string) {
  router.push({ name: 'task-detail', params: { taskId } })
}

function handlePlay(assetId: string) {
  router.push({ name: 'player', params: { assetId } })
}

onMounted(() => {
  refreshRecentTasks()
  progressStore.connect()
})

watch(
  () => taskStore.recentTasks.map((item) => item.id),
  (taskIds) => {
    taskIds.forEach((taskId) => progressStore.subscribe(taskId))
  },
  { immediate: true },
)

onUnmounted(() => {
  progressStore.disconnect()
})
</script>

<template>
  <div class="home-page">
    <div class="content-grid">
      <TaskCreateForm @submit="handleSubmit" />

      <el-card shadow="never" class="anime-section-card recent-card">
        <template #header>
          <div class="section-header">
            <div>
              <p class="section-kicker">Live Queue</p>
              <h2>最近任务</h2>
            </div>
            <p>创建后可直接进入任务详情页继续查看下载、处理和上传状态。</p>
          </div>
        </template>
        <TaskTable :items="recentTasks" @view="handleView" @play="handlePlay" @retry="handleRetry" @sync-download="handleSyncDownload" @delete="handleDelete" />
      </el-card>
    </div>
  </div>
</template>

<style scoped>
.home-page {
  display: grid;
  gap: 20px;
}

.section-kicker {
  margin: 0 0 10px;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.18em;
  color: var(--anime-primary-deep);
}

.content-grid {
  display: grid;
  gap: 24px;
}

.section-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
}

.section-header h2 {
  margin: 0 0 6px;
  color: var(--anime-title);
}

.section-header p {
  margin: 0;
  color: var(--anime-text-soft);
}

@media (max-width: 768px) {
  .section-header {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>