import { defineStore } from 'pinia'
import { ref } from 'vue'

import { connectProgressSocket, subscribeTaskProgress, unsubscribeTaskProgress } from '../api/progress'
import type { ProgressMessage } from '../types/websocket'

export const useProgressStore = defineStore('progress', () => {
  const socket = ref<WebSocket | null>(null)
  const updates = ref<Record<string, ProgressMessage>>({})

  function connect() {
    if (socket.value) {
      return socket.value
    }
    socket.value = connectProgressSocket((message) => {
      updates.value = {
        ...updates.value,
        [message.taskId]: message,
      }
    })
    return socket.value
  }

  function subscribe(taskId: string) {
    const current = connect()
    subscribeTaskProgress(current, taskId)
  }

  function disconnect() {
    if (socket.value) {
      unsubscribeTaskProgress(socket.value)
      socket.value = null
    }
    updates.value = {}
  }

  return {
    socket,
    updates,
    connect,
    subscribe,
    disconnect,
  }
})