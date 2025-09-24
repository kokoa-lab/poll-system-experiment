import axios from 'axios'

const state = {
  polls: [],
  currentPoll: null,
  statistics: {},
  userVoteHistory: [],
  loading: false,
  error: null
}

const getters = {
  polls: state => state.polls,
  currentPoll: state => state.currentPoll,
  statistics: state => state.statistics,
  userVoteHistory: state => state.userVoteHistory,
  loading: state => state.loading,
  error: state => state.error
}

const mutations = {
  SET_LOADING(state, status) {
    state.loading = status
  },
  SET_ERROR(state, error) {
    state.error = error
  },
  SET_POLLS(state, polls) {
    state.polls = polls
  },
  SET_CURRENT_POLL(state, poll) {
    state.currentPoll = poll
  },
  SET_STATISTICS(state, { pollId, stats }) {
    state.statistics = { ...state.statistics, [pollId]: stats }
  },
  SET_USER_VOTE_HISTORY(state, history) {
    state.userVoteHistory = history
  },
  UPDATE_POLL_STATS(state, { pollId, stats }) {
    if (state.currentPoll && state.currentPoll.id === pollId) {
      state.currentPoll = { ...state.currentPoll, ...stats }
    }

    // 투표 목록에서도 업데이트
    const pollIndex = state.polls.findIndex(poll => poll.id === pollId)
    if (pollIndex !== -1) {
      state.polls[pollIndex] = { ...state.polls[pollIndex], ...stats }
    }
  }
}

const actions = {
  async fetchPolls({ commit }, params = {}) {
    commit('SET_LOADING', true)
    commit('SET_ERROR', null)

    try {
      const response = await axios.get('polls/', { params })
      commit('SET_POLLS', response.data.results || response.data)
      return { success: true, data: response.data }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || '투표 목록을 불러오는데 실패했습니다.'
      commit('SET_ERROR', errorMessage)
      return { success: false, error: errorMessage }
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async fetchPoll({ commit }, pollId) {
    commit('SET_LOADING', true)
    commit('SET_ERROR', null)

    try {
      const response = await axios.get(`polls/${pollId}/`)
      commit('SET_CURRENT_POLL', response.data)
      return { success: true, data: response.data }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || '투표 정보를 불러오는데 실패했습니다.'
      commit('SET_ERROR', errorMessage)
      return { success: false, error: errorMessage }
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async createPoll({ commit }, pollData) {
    commit('SET_LOADING', true)
    commit('SET_ERROR', null)

    try {
      const response = await axios.post('polls/', pollData)
      return { success: true, data: response.data }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || '투표 생성에 실패했습니다.'
      commit('SET_ERROR', errorMessage)
      return { success: false, error: errorMessage }
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async voteOnPoll({ commit }, { pollId, choiceId }) {
    commit('SET_LOADING', true)
    commit('SET_ERROR', null)

    try {
      const response = await axios.post(`polls/${pollId}/vote/`, {
        choice: choiceId
      })
      return { success: true, data: response.data }
    } catch (error) {
      const errorMessage = error.response?.data?.error ||
                          error.response?.data?.detail ||
                          '투표에 실패했습니다.'
      commit('SET_ERROR', errorMessage)
      return { success: false, error: errorMessage }
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async checkVoteResult({ commit }, taskId) {
    try {
      const response = await axios.get(`polls/vote-result/${taskId}/`)
      return { success: true, data: response.data }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || '투표 결과 확인에 실패했습니다.'
      return { success: false, error: errorMessage }
    }
  },

  async fetchPollStatistics({ commit }, pollId) {
    try {
      const response = await axios.get(`polls/${pollId}/statistics/`)
      commit('SET_STATISTICS', { pollId, stats: response.data })
      return { success: true, data: response.data }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || '통계 정보를 불러오는데 실패했습니다.'
      commit('SET_ERROR', errorMessage)
      return { success: false, error: errorMessage }
    }
  },

  async fetchUserVoteHistory({ commit }) {
    commit('SET_LOADING', true)
    commit('SET_ERROR', null)

    try {
      const response = await axios.get('polls/user/history/')
      commit('SET_USER_VOTE_HISTORY', response.data)
      return { success: true, data: response.data }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || '투표 기록을 불러오는데 실패했습니다.'
      commit('SET_ERROR', errorMessage)
      return { success: false, error: errorMessage }
    } finally {
      commit('SET_LOADING', false)
    }
  },

  async fetchUserPollStatus({ commit }, pollId) {
    try {
      const response = await axios.get(`polls/${pollId}/user-status/`)
      return { success: true, data: response.data }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || '사용자 투표 상태를 불러오는데 실패했습니다.'
      return { success: false, error: errorMessage }
    }
  },

  async cancelVote({ commit }, voteId) {
    commit('SET_LOADING', true)
    commit('SET_ERROR', null)

    try {
      const response = await axios.delete(`polls/vote/${voteId}/cancel/`)
      return { success: true, data: response.data }
    } catch (error) {
      const errorMessage = error.response?.data?.error ||
                          error.response?.data?.detail ||
                          '투표 취소에 실패했습니다.'
      commit('SET_ERROR', errorMessage)
      return { success: false, error: errorMessage }
    } finally {
      commit('SET_LOADING', false)
    }
  },

  // 실시간 업데이트를 위한 액션
  updatePollStats({ commit }, { pollId, stats }) {
    commit('UPDATE_POLL_STATS', { pollId, stats })
  }
}

export default {
  namespaced: true,
  state,
  getters,
  mutations,
  actions
}