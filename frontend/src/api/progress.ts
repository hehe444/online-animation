import type { ProgressMessage } from '../types/websocket'

function getWsBaseUrl() {
  const apiBase = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api'
  return apiBase.replace(/^http/, 'ws')
}

export function connectProgressSocket(onMessage: (message: ProgressMessage) => void) {
  const socket = new WebSocket(`${getWsBaseUrl()}/progress`)
  socket.onmessage = (event) => {
    try {
      onMessage(JSON.parse(event.data) as ProgressMessage)
    } catch {
      return
    }
  }
  return socket
}

export function subscribeTaskProgress(socket: WebSocket, taskId: string) {
  const subscribe = () => socket.send(JSON.stringify({ taskId }))
  if (socket.readyState === WebSocket.OPEN) {
    subscribe()
    return
  }
  socket.addEventListener('open', subscribe, { once: true })
}

export function unsubscribeTaskProgress(socket: WebSocket) {
  if (socket.readyState === WebSocket.OPEN) {
    socket.close()
  }
}