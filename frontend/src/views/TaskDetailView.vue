<script setup lang="ts">
import { ElMessage, ElMessageBox } from 'element-plus'
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import TaskAssetSummary from '../components/task/TaskAssetSummary.vue'
import TaskFileTree from '../components/task/TaskFileTree.vue'
import TaskLogPanel from '../components/task/TaskLogPanel.vue'
import TaskProgressCard from '../components/task/TaskProgressCard.vue'
import TaskStatusTag from '../components/task/TaskStatusTag.vue'
import TaskTimeline from '../components/task/TaskTimeline.vue'
import { useProgressStore } from '../stores/progress'
import { useTaskStore } from '../stores/task'

const route = useRoute()
const router = useRouter()
const taskStore = useTaskStore()
const progressStore = useProgressStore()
const lastReloadStage = ref('')

const statusRank: Record<string, number> = {
  pending: 0,
  downloading: 1,
  processing: 2,
  uploading: 3,
  ready: 4,
  failed: 5,
}

const taskId = computed(() => route.params.taskId as string)

const retryButtonLabel = computed(() => {
  if (task.value?.errorStage === 'processing') {
    return '重试处理'
  }
  if (task.value?.errorStage === 'uploading') {
    return '重试上传'
  }
  return '重试任务'
})

const task = computed(() => {
  const current = taskStore.currentTask
  const progress = progressStore.updates[taskId.value]
  if (!current || current.id !== taskId.value || !progress) {
    return current
  }
  if ((statusRank[progress.status] ?? -1) < (statusRank[current.status] ?? -1)) {
    return current
  }
  return {
    ...current,
    status: progress.status,
    currentStage: progress.currentStage,
    downloadProgress: progress.downloadProgress,
    uploadProgress: progress.uploadProgress,
    downloadSpeed: progress.downloadSpeed,
  }
})

async function loadTask() {
  await Promise.all([
    taskStore.fetchTaskDetail(taskId.value),
    taskStore.fetchTaskFiles(taskId.value),
    taskStore.fetchTaskAssets(taskId.value),
  ])
}

async function refreshTask() {
  try {
    await loadTask()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载任务详情失败')
  }
}

function goToPlayer() {
  if (!task.value?.primaryAssetId) return
  router.push({ name: 'player', params: { assetId: task.value.primaryAssetId } })
}

async function handleRetry() {
  try {
    await taskStore.retryFailedTask(taskId.value)
    ElMessage.success('任务已进入重试队列')
    await loadTask()
    progressStore.subscribe(taskId.value)
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '任务重试失败')
  }
}

async function handleSyncDownload() {
  try {
    await taskStore.syncTaskDownloadStatus(taskId.value)
    ElMessage.success('已向 qBittorrent 重新拉取下载状态')
    await loadTask()
    progressStore.subscribe(taskId.value)
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '同步下载状态失败')
  }
}

async function handleDelete() {
  try {
    await ElMessageBox.confirm('将删除该任务的数据库记录，以及项目下载目录/输出目录下的相关本地文件。是否继续？', '确认移除任务', {
      type: 'warning',
      confirmButtonText: '确认移除',
      cancelButtonText: '取消',
    })
    await taskStore.removeTask(taskId.value)
    ElMessage.success('任务已移除')
    router.push({ name: 'task-list' })
  } catch (error) {
    if (error === 'cancel' || error === 'close') {
      return
    }
    ElMessage.error(error instanceof Error ? error.message : '移除任务失败')
  }
}

onMounted(async () => {
  await refreshTask()
  progressStore.subscribe(taskId.value)
})

watch(taskId, async () => {
  await refreshTask()
  progressStore.subscribe(taskId.value)
})

watch(
  () => progressStore.updates[taskId.value]?.currentStage,
  async (currentStage) => {
    if (!currentStage || currentStage === lastReloadStage.value) {
      return
    }
    if (["扫描文件中", "识别主视频中", "文件扫描完成，待转码", "视频处理中", "媒体处理完成，待上传", "上传 OSS 中", "已完成"].includes(currentStage)) {
      lastReloadStage.value = currentStage
      await refreshTask()
    }
  },
)

onUnmounted(() => {
  progressStore.disconnect()
})
</script>

<template>
  <div v-if="task" class="detail-grid">
    <section class="detail-hero anime-section-card">
      <div>
        <p class="eyebrow">Task Focus</p>
        <h2>{{ task.taskName }}</h2>
        <p class="muted">{{ task.currentStage }}</p>
      </div>
      <div class="hero-meta">
        <div class="meta-pill">
          <span>文件数</span>
          <strong>{{ task.fileCount }}</strong>
        </div>
        <div class="meta-pill">
          <span>下载</span>
          <strong>{{ Number(task.downloadProgress || 0) }}%</strong>
        </div>
        <div class="meta-pill">
          <span>上传</span>
          <strong>{{ Number(task.uploadProgress || 0) }}%</strong>
        </div>
      </div>
    </section>

    <el-card shadow="never" class="anime-section-card">
      <div class="detail-header">
        <div>
          <p class="eyebrow">任务详情</p>
          <h2>{{ task.taskName }}</h2>
          <p class="muted">{{ task.magnetUrl }}</p>
        </div>
        <TaskStatusTag :status="task.status" />
      </div>
      <el-descriptions :column="2" border>
        <el-descriptions-item label="文件总数">{{ task.fileCount }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ task.createdAt }}</el-descriptions-item>
        <el-descriptions-item label="默认主视频">{{ task.primaryVideoName || '--' }}</el-descriptions-item>
        <el-descriptions-item label="默认字幕">{{ task.defaultSubtitleName || '--' }}</el-descriptions-item>
        <el-descriptions-item label="封面">{{ task.posterName || '--' }}</el-descriptions-item>
        <el-descriptions-item label="错误阶段">{{ task.errorStage || '--' }}</el-descriptions-item>
      </el-descriptions>
      <el-alert v-if="task.errorMessage" class="alert-gap" type="error" :closable="false" :title="task.errorMessage" />
      <el-space class="action-row" wrap>
        <el-button @click="router.push({ name: 'task-list' })">返回列表</el-button>
        <el-button v-if="['pending', 'downloading'].includes(task.status)" @click="handleSyncDownload">同步下载状态</el-button>
        <el-button v-if="task.status === 'failed'" type="warning" @click="handleRetry">{{ retryButtonLabel }}</el-button>
        <el-button type="danger" plain @click="handleDelete">移除任务</el-button>
        <el-button v-if="task.status === 'ready' && task.primaryAssetId" type="success" @click="goToPlayer">在线播放</el-button>
      </el-space>
    </el-card>

    <TaskProgressCard
      :download-progress="task.downloadProgress"
      :upload-progress="task.uploadProgress"
      :download-speed="task.downloadSpeed"
      :downloaded-size="task.downloadedSize"
      :total-size="task.totalSize"
    />

    <TaskTimeline :status="task.status" :current-stage="task.currentStage" />
    <TaskAssetSummary :task="task" :assets="taskStore.currentAssets" />
    <TaskFileTree :nodes="taskStore.currentFiles" />
    <TaskLogPanel :logs="task.logs" />
  </div>
</template>

<style scoped>
.detail-grid {
  display: grid;
  gap: 24px;
}

.detail-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(320px, 0.8fr);
  gap: 24px;
  padding: 28px;
}

.hero-meta {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.meta-pill {
  padding: 18px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.58);
  border: 1px solid rgba(206, 171, 187, 0.24);
}

.meta-pill span,
.meta-pill strong {
  display: block;
}

.meta-pill span {
  color: var(--anime-text-soft);
}

.meta-pill strong {
  margin-top: 10px;
  font-size: 26px;
  color: var(--anime-title);
}

.detail-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 20px;
}

.eyebrow {
  margin: 0 0 6px;
  color: var(--anime-primary-deep);
  text-transform: uppercase;
  letter-spacing: 0.12em;
  font-size: 12px;
}

h2 {
  margin: 0 0 8px;
  color: var(--anime-title);
}

.muted {
  margin: 0;
  color: var(--anime-text-soft);
  word-break: break-all;
}

.alert-gap {
  margin-top: 16px;
}

.action-row {
  margin-top: 16px;
}

@media (max-width: 900px) {
  .detail-hero {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .detail-hero {
    padding: 22px;
  }

  .hero-meta {
    grid-template-columns: 1fr;
  }
}
</style>