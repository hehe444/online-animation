import { http } from './http'
import type { PlayInfo } from '../types/asset'

export async function getPlayInfo(assetId: string) {
  const response = await http.get<PlayInfo>(`/assets/${assetId}/play`)
  return response.data
}