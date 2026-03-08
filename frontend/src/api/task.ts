import { http } from './http'
import type { AssetItem } from '../types/asset'
import type { TaskFileTreeResponse } from '../types/file'
import type { CreateTaskPayload, TaskDetail, TaskListResponse } from '../types/task'

export async function createTask(payload: CreateTaskPayload) {
  const response = await http.post('/tasks', payload)
  return response.data
}

export async function retryTask(taskId: string) {
  const response = await http.post(`/tasks/${taskId}/retry`)
  return response.data
}

export async function syncDownloadStatus(taskId: string) {
  const response = await http.post(`/tasks/${taskId}/sync-download`)
  return response.data
}

export async function deleteTask(taskId: string) {
  await http.delete(`/tasks/${taskId}`)
}

export async function getTaskList(params: { page?: number; pageSize?: number; status?: string; keyword?: string }) {
  const response = await http.get<TaskListResponse>('/tasks', { params })
  return response.data
}

export async function getTaskDetail(taskId: string) {
  const response = await http.get<TaskDetail>(`/tasks/${taskId}`)
  return response.data
}

export async function getTaskFiles(taskId: string) {
  const response = await http.get<TaskFileTreeResponse>(`/tasks/${taskId}/files`)
  return response.data
}

export async function getTaskAssets(taskId: string) {
  const response = await http.get<AssetItem[]>(`/tasks/${taskId}/assets`)
  return response.data
}