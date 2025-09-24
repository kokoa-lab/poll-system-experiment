import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import store from './store'
import axios from 'axios'
import './style.css'

// Axios 기본 설정
axios.defaults.baseURL = 'http://localhost:8000/api/'
axios.defaults.headers.common['Content-Type'] = 'application/json'

// 요청 인터셉터: 토큰 자동 첨부
axios.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 응답 인터셉터: 토큰 만료 처리
axios.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      try {
        const refreshToken = localStorage.getItem('refresh_token')
        if (refreshToken) {
          const response = await axios.post('auth/token/refresh/', {
            refresh: refreshToken
          })

          const newToken = response.data.access
          localStorage.setItem('access_token', newToken)
          originalRequest.headers.Authorization = `Bearer ${newToken}`

          return axios(originalRequest)
        }
      } catch (refreshError) {
        // 리프레시 토큰도 만료된 경우
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        store.dispatch('auth/logout')
        router.push('/login')
      }
    }

    return Promise.reject(error)
  }
)

const app = createApp(App)

app.config.globalProperties.$http = axios
app.use(store).use(router).mount('#app')