export interface TaskFileNode {
  id: string
  name: string
  type: string
  path: string
  size: number
  playable: boolean
  selectedAsMain: boolean
  isDir: boolean
  children: TaskFileNode[]
}

export interface TaskFileTreeResponse {
  taskId: string
  fileTree: TaskFileNode[]
}