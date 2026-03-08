<script setup lang="ts">
import type { TaskLogItem } from '../../types/task'

defineProps<{
  logs: TaskLogItem[]
}>()
</script>

<template>
  <el-card shadow="never" class="anime-section-card">
    <template #header>
      <div>
        <p class="kicker">Task Log</p>
        <h3>任务日志</h3>
      </div>
    </template>

    <el-empty v-if="logs.length === 0" description="暂无日志" />
    <el-timeline v-else>
      <el-timeline-item
        v-for="log in logs"
        :key="log.id"
        :timestamp="log.created_at"
        :type="log.level === 'error' ? 'danger' : 'primary'"
      >
        <strong>{{ log.stage }}</strong>
        <p>{{ log.message }}</p>
      </el-timeline-item>
    </el-timeline>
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

p {
  margin: 6px 0 0;
  color: var(--anime-text-soft);
}
</style>