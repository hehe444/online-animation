<script setup lang="ts">
import { ElMessage, ElMessageBox } from 'element-plus'
import { computed, onMounted, onUnmounted, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'

import TaskTable from '../components/task/TaskTable.vue'
import { useProgressStore } from '../stores/progress'
import { useTaskStore } from '../stores/task'

const taskStore = useTaskStore()
const progressStore = useProgressStore()
const router = useRouter()
const filters = reactive({
  keyword: '',
  status: '',
})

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

const visibleTasks = computed(() =>
  taskStore.list.map((item) => mergeTaskWithProgress(item)),
)

const summaryCards = computed(() => {
  const items = visibleTasks.value
  return [
    { label: '总任务数', value: items.length },
    { label: '下载中', value: items.filter((item) => item.status === 'downloading').length },
    { label: '处理中', value: items.filter((item) => item.status === 'processing').length },
    { label: '已完成', value: items.filter((item) => item.status === 'ready').length },
  ]
})

function fetchList() {
  return taskStore.fetchTaskList({ page: 1, pageSize: 20, keyword: filters.keyword || undefined, status: filters.status || undefined })
}

async function refreshList() {
  try {
    await fetchList()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载任务列表失败')
  }
}

function handleView(taskId: string) {
  router.push({ name: 'task-detail', params: { taskId } })
}

function handlePlay(assetId: string) {
  router.push({ name: 'player', params: { assetId } })
}

async function handleRetry(taskId: string) {
  try {
    await taskStore.retryFailedTask(taskId)
    ElMessage.success('任务已进入重试队列')
    await fetchList()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '任务重试失败')
  }
}

async function handleSyncDownload(taskId: string) {
  try {
    await taskStore.syncTaskDownloadStatus(taskId)
    ElMessage.success('已向 qBittorrent 重新拉取下载状态')
    await fetchList()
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
    await fetchList()
  } catch (error) {
    if (error === 'cancel' || error === 'close') {
      return
    }
    ElMessage.error(error instanceof Error ? error.message : '移除任务失败')
  }
}

onMounted(() => {
  refreshList()
  progressStore.connect()
})

watch(
  () => taskStore.list.map((item) => item.id),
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
  <div class="list-page">
    <section class="list-hero anime-section-card">
      <div>
        <p class="kicker">Task Archive</p>
        <h2>任务列表</h2>
        <p class="hero-text">集中查看任务状态、文件数量、当前阶段与异常重试入口，保持任务链路一眼可见。</p>
      </div>
      <div class="summary-strip">
        <div v-for="card in summaryCards" :key="card.label" class="summary-card">
          <span>{{ card.label }}</span>
          <strong>{{ card.value }}</strong>
        </div>
      </div>
    </section>

    <el-card shadow="never" class="anime-section-card">
      <template #header>
        <div class="toolbar">
          <div>
            <h3>筛选任务</h3>
            <p>按任务名、磁力链接关键词或任务状态快速过滤。</p>
          </div>
          <el-space wrap class="toolbar-actions">
            <el-input v-model="filters.keyword" placeholder="搜索任务名或磁力链接" clearable style="width: 240px" />
            <el-select v-model="filters.status" placeholder="状态筛选" clearable style="width: 160px">
              <el-option label="等待开始" value="pending" />
              <el-option label="下载中" value="downloading" />
              <el-option label="处理中" value="processing" />
              <el-option label="上传中" value="uploading" />
              <el-option label="已完成" value="ready" />
              <el-option label="失败" value="failed" />
            </el-select>
            <el-button type="success" @click="fetchList">查询</el-button>
          </el-space>
        </div>
      </template>

      <TaskTable :items="visibleTasks" :loading="taskStore.loading" @view="handleView" @play="handlePlay" @retry="handleRetry" @sync-download="handleSyncDownload" @delete="handleDelete" />
    </el-card>
  </div>
</template>

<style scoped>
.list-page {
  display: grid;
  gap: 24px;
}

.list-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(320px, 0.8fr);
  gap: 24px;
  padding: 28px;
}

.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

h2,
h3 {
  margin: 0 0 6px;
  color: var(--anime-title);
}

.kicker {
  margin: 0 0 10px;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.18em;
  color: var(--anime-primary-deep);
}

p {
  margin: 0;
  color: var(--anime-text-soft);
}

.hero-text {
  max-width: 560px;
  line-height: 1.7;
}

.summary-strip {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.summary-card {
  padding: 18px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.62);
  border: 1px solid rgba(206, 171, 187, 0.26);
}

.summary-card span,
.summary-card strong {
  display: block;
}

.summary-card span {
  color: var(--anime-text-soft);
}

.summary-card strong {
  margin-top: 10px;
  font-size: 28px;
  color: var(--anime-title);
}

.toolbar-actions {
  justify-content: flex-end;
}

@media (max-width: 768px) {
  .list-hero {
    grid-template-columns: 1fr;
    padding: 22px;
  }

  .summary-strip {
    grid-template-columns: 1fr 1fr;
  }

  .toolbar {
    flex-direction: column;
    align-items: flex-start;
  }

  .toolbar-actions {
    width: 100%;
  }
}
</style>