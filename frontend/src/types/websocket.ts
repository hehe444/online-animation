import type { TaskStatus } from './task'

export interface ProgressMessage {
  taskId: string
  status: TaskStatus
  currentStage: string
  downloadProgress: number
  uploadProgress: number
  downloadSpeed: number
  message: string
}