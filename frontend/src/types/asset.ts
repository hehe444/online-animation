export interface AssetItem {
  id: string
  taskId: string
  assetType: string
  title: string
  outputFormat?: string | null
  resolution?: string | null
  durationSeconds?: number | null
  fileSize: number
  isPrimary: boolean
  cdnUrl?: string | null
}

export interface PlayInfo {
  assetId: string
  taskId: string
  title: string
  videoUrl: string
  subtitleUrl?: string | null
  posterUrl?: string | null
  resolution?: string | null
  durationSeconds?: number | null
}