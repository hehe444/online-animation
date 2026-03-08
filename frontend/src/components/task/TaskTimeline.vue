<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  status: string
  currentStage: string
}>()

const stages = ['pending', 'downloading', 'processing', 'uploading', 'ready']

const active = computed(() => {
  const index = stages.indexOf(props.status)
  return index >= 0 ? index + 1 : 1
})
</script>

<template>
  <el-card shadow="never" class="anime-section-card">
    <template #header>
      <div>
        <p class="kicker">Pipeline</p>
        <h3>当前阶段</h3>
        <p>{{ currentStage }}</p>
      </div>
    </template>
    <el-steps :active="active" finish-status="success" simple>
      <el-step title="创建任务" />
      <el-step title="下载中" />
      <el-step title="处理中" />
      <el-step title="上传中" />
      <el-step title="已完成" />
    </el-steps>
  </el-card>
</template>

<style scoped>
h3 {
  margin: 0 0 4px;
  color: var(--anime-title);
}

.kicker {
  margin: 0 0 8px;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.18em;
  color: var(--anime-primary-deep);
}

p {
  margin: 0;
  color: var(--anime-text-soft);
}
</style>