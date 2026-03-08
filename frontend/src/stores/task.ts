import { defineStore } from 'pinia'
import { ref } from 'vue'

import { createTask, deleteTask, getTaskAssets, getTaskDetail, getTaskFiles, getTaskList, retryTask, syncDownloadStatus } from '../api/task'
import type { AssetItem } from '../types/asset'
import type { TaskFileNode } from '../types/file'
import type { CreateTaskPayload, TaskDetail, TaskListItem } from '../types/task'

export const useTaskStore = defineStore('task', () => {
  const list = ref<TaskListItem[]>([])
  const recentTasks = ref<TaskListItem[]>([])
  const total = ref(0)
  const currentTask = ref<TaskDetail | null>(null)
  const currentFiles = ref<TaskFileNode[]>([])
  const currentAssets = ref<AssetItem[]>([])
  const loading = ref(false)

  async function createNewTask(payload: CreateTaskPayload) {
    return createTask(payload)
  }

  async function retryFailedTask(taskId: string) {
    return retryTask(taskId)
  }

  async function syncTaskDownloadStatus(taskId: string) {
    return syncDownloadStatus(taskId)
  }

  async function removeTask(taskId: string) {
    await deleteTask(taskId)
    list.value = list.value.filter((item) => item.id !== taskId)
    recentTasks.value = recentTasks.value.filter((item) => item.id !== taskId)
    if (currentTask.value?.id === taskId) {
      currentTask.value = null
      currentFiles.value = []
      currentAssets.value = []
    }
  }

  async function fetchTaskList(params: { page?: number; pageSize?: number; status?: string; keyword?: string } = {}) {
    loading.value = true
    try {
      const response = await getTaskList(params)
      list.value = response.items
      total.value = response.total
      return response
    } finally {
      loading.value = false
    }
  }

  async function fetchRecentTasks() {
    const response = await getTaskList({ page: 1, pageSize: 5 })
    recentTasks.value = response.items
  }

  async function fetchTaskDetail(taskId: string) {
    currentTask.value = await getTaskDetail(taskId)
  }

  async function fetchTaskFiles(taskId: string) {
    const response = await getTaskFiles(taskId)
    currentFiles.value = response.fileTree
  }

  async function fetchTaskAssets(taskId: string) {
    currentAssets.value = await getTaskAssets(taskId)
  }

  return {
    list,
    recentTasks,
    total,
    currentTask,
    currentFiles,
    currentAssets,
    loading,
    createNewTask,
    retryFailedTask,
    syncTaskDownloadStatus,
    removeTask,
    fetchTaskList,
    fetchRecentTasks,
    fetchTaskDetail,
    fetchTaskFiles,
    fetchTaskAssets,
  }
})