<template>
  <div class="home">
    <div class="header">
      <h1>투표 목록</h1>
      <router-link to="/create-poll" class="btn btn-primary">새 투표 만들기</router-link>
    </div>

    <div class="filters">
      <div class="filter-group">
        <label class="form-label">투표 유형:</label>
        <select v-model="filters.type" @change="fetchPolls" class="form-control">
          <option value="">전체</option>
          <option value="yes_no">찬반투표</option>
          <option value="multiple_choice">객관식투표</option>
        </select>
      </div>

      <div class="filter-group">
        <label class="form-check">
          <input
            v-model="filters.activeOnly"
            @change="fetchPolls"
            type="checkbox"
            class="form-check-input"
          />
          진행 중인 투표만 보기
        </label>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      투표 목록을 불러오는 중...
    </div>

    <div v-else-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <div v-else-if="polls.length === 0" class="empty-state">
      <h3>투표가 없습니다</h3>
      <p>새로운 투표를 만들어보세요!</p>
      <router-link to="/create-poll" class="btn btn-primary">투표 만들기</router-link>
    </div>

    <div v-else class="polls-grid">
      <div
        v-for="poll in polls"
        :key="poll.id"
        class="poll-card"
        @click="goToPoll(poll.id)"
      >
        <div class="poll-header">
          <h3>{{ poll.title }}</h3>
          <span class="poll-type-badge" :class="poll.poll_type">
            {{ poll.poll_type === 'yes_no' ? '찬반투표' : '객관식투표' }}
          </span>
        </div>

        <div class="poll-description">
          {{ poll.description || '설명이 없습니다.' }}
        </div>

        <div class="poll-stats">
          <div class="stat">
            <strong>{{ poll.total_votes }}</strong>
            <span>총 투표</span>
          </div>
          <div class="stat">
            <strong>{{ poll.total_participants }}</strong>
            <span>참여자</span>
          </div>
        </div>

        <div class="poll-dates">
          <div>시작: {{ formatDate(poll.start_date) }}</div>
          <div>종료: {{ formatDate(poll.end_date) }}</div>
        </div>

        <div class="poll-status">
          <span
            class="status-badge"
            :class="getPollStatus(poll).class"
          >
            {{ getPollStatus(poll).text }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { usePollListWebSocket } from '../composables/useWebSocket'

export default {
  name: 'Home',
  setup() {
    const store = useStore()
    const router = useRouter()

    const filters = ref({
      type: '',
      activeOnly: false
    })

    const polls = computed(() => store.getters['polls/polls'])
    const loading = computed(() => store.getters['polls/loading'])
    const error = computed(() => store.getters['polls/error'])

    // WebSocket 연결
    const { isConnected } = usePollListWebSocket()

    const fetchPolls = async () => {
      const params = {}
      if (filters.value.type) params.type = filters.value.type
      if (filters.value.activeOnly) params.active_only = 'true'

      await store.dispatch('polls/fetchPolls', params)
    }

    const goToPoll = (pollId) => {
      router.push(`/poll/${pollId}`)
    }

    const formatDate = (dateString) => {
      return new Date(dateString).toLocaleString('ko-KR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    const getPollStatus = (poll) => {
      const now = new Date()
      const start = new Date(poll.start_date)
      const end = new Date(poll.end_date)

      if (now < start) {
        return { text: '시작 전', class: 'pending' }
      } else if (now > end) {
        return { text: '종료됨', class: 'ended' }
      } else {
        return { text: '진행 중', class: 'active' }
      }
    }

    onMounted(() => {
      fetchPolls()
    })

    return {
      filters,
      polls,
      loading,
      error,
      fetchPolls,
      goToPoll,
      formatDate,
      getPollStatus,
      isConnected
    }
  }
}
</script>

<style scoped>
.home {
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.header h1 {
  margin: 0;
  color: #2c3e50;
}

.filters {
  display: flex;
  gap: 2rem;
  margin-bottom: 2rem;
  padding: 1rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.filter-group select {
  min-width: 150px;
}

.loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  padding: 3rem;
  text-align: center;
  color: #6c757d;
}

.empty-state {
  text-align: center;
  padding: 3rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.empty-state h3 {
  color: #6c757d;
  margin-bottom: 1rem;
}

.polls-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 1.5rem;
}

.poll-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  padding: 1.5rem;
  cursor: pointer;
  transition: all 0.2s;
}

.poll-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.15);
}

.poll-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
}

.poll-header h3 {
  margin: 0;
  color: #2c3e50;
  font-size: 1.25rem;
  flex: 1;
  margin-right: 1rem;
}

.poll-type-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 500;
  text-transform: uppercase;
}

.poll-type-badge.yes_no {
  background-color: #e3f2fd;
  color: #1976d2;
}

.poll-type-badge.multiple_choice {
  background-color: #f3e5f5;
  color: #7b1fa2;
}

.poll-description {
  color: #6c757d;
  margin-bottom: 1rem;
  line-height: 1.5;
}

.poll-stats {
  display: flex;
  gap: 2rem;
  margin-bottom: 1rem;
}

.stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.stat strong {
  font-size: 1.5rem;
  color: #2c3e50;
}

.stat span {
  font-size: 0.875rem;
  color: #6c757d;
}

.poll-dates {
  font-size: 0.875rem;
  color: #6c757d;
  margin-bottom: 1rem;
}

.poll-dates div {
  margin-bottom: 0.25rem;
}

.poll-status {
  display: flex;
  justify-content: flex-end;
}

.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 500;
  text-transform: uppercase;
}

.status-badge.active {
  background-color: #d4edda;
  color: #155724;
}

.status-badge.pending {
  background-color: #fff3cd;
  color: #856404;
}

.status-badge.ended {
  background-color: #f8d7da;
  color: #721c24;
}

@media (max-width: 768px) {
  .header {
    flex-direction: column;
    gap: 1rem;
    align-items: stretch;
  }

  .filters {
    flex-direction: column;
    gap: 1rem;
  }

  .polls-grid {
    grid-template-columns: 1fr;
  }

  .poll-header {
    flex-direction: column;
    gap: 0.5rem;
  }

  .poll-stats {
    justify-content: space-around;
  }
}
</style>