import axios from 'axios'

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000/api',
  timeout: 30000,
})

http.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.code === 'ECONNABORTED') {
      return Promise.reject(new Error('请求超时，请确认后端服务仍在运行后重试'))
    }
    const detail = error?.response?.data?.detail
    if (typeof detail === 'string' && detail) {
      return Promise.reject(new Error(detail))
    }
    return Promise.reject(error)
  },
)