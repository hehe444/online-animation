<script setup lang="ts">
import type { TaskFileNode } from '../../types/file'

defineProps<{
  nodes: TaskFileNode[]
}>()

function formatSize(value: number) {
  if (!value) return '--'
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
    <template #header>
      <div class="tree-header">
        <p class="kicker">Source Tree</p>
        <h3>树状文件结构</h3>
        <p>目录、视频、字幕、图片和其他文件统一由后端返回树状结构。</p>
      </div>
    </template>

    <el-empty v-if="nodes.length === 0" description="暂无文件结构" />
    <el-tree v-else :data="nodes" node-key="id" default-expand-all>
      <template #default="{ data }">
        <div class="tree-node">
          <div class="tree-node__main">
            <strong>[{{ data.type }}]</strong>
            <span>{{ data.name }}</span>
          </div>
          <div class="tree-node__meta">
            <el-tag v-if="data.selectedAsMain" type="success" effect="light">默认主视频</el-tag>
            <el-tag v-else-if="data.playable" type="warning" effect="light">候选播放文件</el-tag>
            <span>{{ formatSize(data.size) }}</span>
          </div>
        </div>
      </template>
    </el-tree>
  </el-card>
</template>

<style scoped>
.tree-header h3 {
  margin: 0 0 6px;
  color: var(--anime-title);
}

.kicker {
  margin: 0 0 8px;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.18em;
  color: var(--anime-primary-deep);
}

.tree-header p {
  margin: 0;
  color: var(--anime-text-soft);
}

.tree-node {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.tree-node__main {
  display: flex;
  align-items: center;
  gap: 8px;
}

.tree-node__meta {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--anime-text-soft);
}
</style>