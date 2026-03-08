<script setup lang="ts">
import { ElMessage } from 'element-plus'
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { getPlayInfo } from '../api/asset'
import { getTaskFiles } from '../api/task'
import VideoPlayerPanel from '../components/player/VideoPlayerPanel.vue'
import TaskFileTree from '../components/task/TaskFileTree.vue'
import type { TaskFileNode } from '../types/file'
import type { PlayInfo } from '../types/asset'

const route = useRoute()
const router = useRouter()
const playInfo = ref<PlayInfo | null>(null)
const fileTree = ref<TaskFileNode[]>([])
const loading = ref(true)
const errorMessage = ref('')

onMounted(async () => {
  try {
    playInfo.value = await getPlayInfo(route.params.assetId as string)
    const fileResponse = await getTaskFiles(playInfo.value.taskId)
    fileTree.value = fileResponse.fileTree
  } catch (error) {
    errorMessage.value = '播放信息加载失败，请确认资源已完成上传并生成播放地址。'
    ElMessage.error(errorMessage.value)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div class="player-grid">
    <el-skeleton v-if="loading" :rows="8" animated />
    <el-result v-else-if="errorMessage" icon="error" title="播放信息不可用" :sub-title="errorMessage">
      <template #extra>
        <el-button @click="router.push({ name: 'task-list' })">返回任务列表</el-button>
      </template>
    </el-result>
    <template v-else-if="playInfo">
      <section class="player-hero anime-section-card">
        <div>
          <p class="eyebrow">Player Mode</p>
          <h2>{{ playInfo.title }}</h2>
          <p class="hero-text">主视频、字幕和封面已经切换为可播放资产，右侧文件树仍保留原始任务结构，方便回看来源文件。</p>
        </div>
        <div class="hero-actions">
          <div class="hero-chip">
            <span>分辨率</span>
            <strong>{{ playInfo.resolution || '--' }}</strong>
          </div>
          <div class="hero-chip">
            <span>时长</span>
            <strong>{{ playInfo.durationSeconds || '--' }}</strong>
          </div>
          <el-button @click="router.push({ name: 'task-detail', params: { taskId: playInfo.taskId } })">返回任务详情</el-button>
        </div>
      </section>

      <el-card shadow="never" class="anime-section-card">
        <VideoPlayerPanel :video-url="playInfo.videoUrl" :subtitle-url="playInfo.subtitleUrl" :poster-url="playInfo.posterUrl" />
        <el-descriptions :column="2" border class="desc-gap">
          <el-descriptions-item label="播放地址">{{ playInfo.videoUrl }}</el-descriptions-item>
          <el-descriptions-item label="分辨率">{{ playInfo.resolution || '--' }}</el-descriptions-item>
          <el-descriptions-item label="字幕地址">{{ playInfo.subtitleUrl || '--' }}</el-descriptions-item>
          <el-descriptions-item label="时长">{{ playInfo.durationSeconds || '--' }}</el-descriptions-item>
        </el-descriptions>
      </el-card>
      <TaskFileTree :nodes="fileTree" />
    </template>
  </div>
</template>

<style scoped>
.player-grid {
  display: grid;
  gap: 24px;
}

.player-hero {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(300px, 0.8fr);
  gap: 24px;
  padding: 28px;
}

.hero-actions {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  align-content: start;
}

.eyebrow {
  margin: 0 0 6px;
  color: var(--anime-primary-deep);
  text-transform: uppercase;
  letter-spacing: 0.12em;
  font-size: 12px;
}

h2 {
  margin: 0 0 10px;
  color: var(--anime-title);
}

.hero-text {
  margin: 0;
  max-width: 620px;
  line-height: 1.7;
  color: var(--anime-text-soft);
}

.hero-chip {
  padding: 18px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.58);
  border: 1px solid rgba(206, 171, 187, 0.24);
}

.hero-chip span,
.hero-chip strong {
  display: block;
}

.hero-chip span {
  color: var(--anime-text-soft);
}

.hero-chip strong {
  margin-top: 10px;
  font-size: 26px;
  color: var(--anime-title);
}

.desc-gap {
  margin-top: 20px;
}

@media (max-width: 900px) {
  .player-hero {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .player-hero {
    padding: 22px;
  }

  .hero-actions {
    grid-template-columns: 1fr;
  }
}
</style>