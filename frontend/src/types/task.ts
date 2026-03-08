export type TaskStatus = 'pending' | 'downloading' | 'processing' | 'uploading' | 'ready' | 'failed'

export interface TaskLogItem {
  id: number
  stage: string
  level: string
  message: string
  created_at: string
}

export interface TaskListItem {
  id: string
  taskName: string
  status: TaskStatus
  currentStage: string
  fileCount: number
  downloadProgress: number
  uploadProgress: number
  errorStage?: string | null
  errorMessage?: string | null
  updatedAt: string
  primaryAssetId?: string | null
}

export interface TaskListResponse {
  total: number
  items: TaskListItem[]
}

export interface TaskDetail {
  id: string
  taskName: string
  magnetUrl: string
  status: TaskStatus
  currentStage: string
  fileCount: number
  downloadProgress: number
  uploadProgress: number
  totalSize: number
  downloadedSize: number
  downloadSpeed: number
  errorStage?: string | null
  errorMessage?: string | null
  primaryVideoName?: string | null
  defaultSubtitleName?: string | null
  posterName?: string | null
  primaryAssetId?: string | null
  createdAt: string
  updatedAt: string
  logs: TaskLogItem[]
}

export interface CreateTaskPayload {
  taskName?: string
  magnetUrl: string
}