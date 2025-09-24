import axios from 'axios'

const state = {
  user: null,
  token: localStorage.getItem('access_token') || null,
  refreshToken: localStorage.getItem('refresh_token') || null,
  isAuthenticated: false
}

const getters = {
  isAuthenticated: state => !!state.token && !!state.user,
  user: state => state.user,
  token: state => state.token
}

const mutations = {
  SET_USER(state, user) {
    state.user = user
  },
  SET_TOKEN(state, token) {
    state.token = token
    if (token) {
      localStorage.setItem('access_token', token)
    } else {
      localStorage.removeItem('access_token')
    }
  },
  SET_REFRESH_TOKEN(state, refreshToken) {
    state.refreshToken = refreshToken
    if (refreshToken) {
      localStorage.setItem('refresh_token', refreshToken)
    } else {
      localStorage.removeItem('refresh_token')
    }
  },
  SET_AUTHENTICATED(state, status) {
    state.isAuthenticated = status
  },
  CLEAR_AUTH(state) {
    state.user = null
    state.token = null
    state.refreshToken = null
    state.isAuthenticated = false
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }
}

const actions = {
  async login({ commit, dispatch }, credentials) {
    try {
      const response = await axios.post('auth/token/', credentials)
      const { access, refresh } = response.data

      commit('SET_TOKEN', access)
      commit('SET_REFRESH_TOKEN', refresh)

      // 사용자 정보 가져오기
      await dispatch('fetchUser')

      return { success: true }
    } catch (error) {
      commit('CLEAR_AUTH')
      return {
        success: false,
        error: error.response?.data?.detail || '로그인에 실패했습니다.'
      }
    }
  },

  async fetchUser({ commit, state }) {
    if (!state.token) return

    try {
      // JWT에서 사용자 ID 추출
      const payload = JSON.parse(atob(state.token.split('.')[1]))
      const userId = payload.user_id

      // 사용자 정보는 JWT payload에서 가져오거나 별도 API 호출
      commit('SET_USER', { id: userId })
      commit('SET_AUTHENTICATED', true)
    } catch (error) {
      commit('CLEAR_AUTH')
    }
  },

  async logout({ commit }) {
    commit('CLEAR_AUTH')
  },

  async checkAuth({ dispatch, state }) {
    if (state.token) {
      await dispatch('fetchUser')
    }
  },

  async register({ commit }, userData) {
    try {
      const response = await axios.post('polls/auth/register/', userData)

      if (response.data.success) {
        return {
          success: true,
          message: response.data.message,
          user: response.data.user
        }
      } else {
        return {
          success: false,
          errors: response.data.errors
        }
      }
    } catch (error) {
      return {
        success: false,
        errors: error.response?.data?.errors || {},
        message: error.response?.data?.message || '회원가입에 실패했습니다.'
      }
    }
  }
}

export default {
  namespaced: true,
  state,
  getters,
  mutations,
  actions
}