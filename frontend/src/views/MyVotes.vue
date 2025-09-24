<template>
  <div class="my-votes">
    <h1>내 투표 기록</h1>

    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      투표 기록을 불러오는 중...
    </div>

    <div v-else-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <div v-else-if="voteHistory.length === 0" class="empty-state">
      <h3>아직 참여한 투표가 없습니다</h3>
      <p>투표에 참여해보세요!</p>
      <router-link to="/" class="btn btn-primary">투표 목록 보기</router-link>
    </div>

    <div v-else class="vote-history-list">
      <div
        v-for="vote in voteHistory"
        :key="vote.poll_id"
        class="vote-history-card"
      >
        <div class="vote-header">
          <h3>{{ vote.poll_title }}</h3>
          <div class="vote-count">{{ vote.vote_count }}번 투표</div>
        </div>

        <div class="voted-choices">
          <h4>선택한 항목:</h4>
          <div class="choices-list">
            <div
              v-for="choice in vote.choices"
              :key="choice.choice__id"
              class="choice-item"
            >
              <div class="choice-info">
                <span class="choice-text">{{ choice.choice__text }}</span>
                <span class="vote-time">{{ formatDate(choice.voted_at) }}</span>
              </div>
              <button
                v-if="canCancelVote(vote.poll_id)"
                @click="confirmCancelVote(choice.id)"
                class="btn btn-sm btn-danger"
                :disabled="cancellingVotes.has(choice.id)"
              >
                <span v-if="cancellingVotes.has(choice.id)" class="spinner-sm"></span>
                취소
              </button>
            </div>
          </div>
        </div>

        <div class="vote-actions">
          <router-link
            :to="`/poll/${vote.poll_id}`"
            class="btn btn-sm btn-primary"
          >
            투표 보기
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { computed, onMounted, ref } from 'vue'
import { useStore } from 'vuex'

export default {
  name: 'MyVotes',
  setup() {
    const store = useStore()

    const voteHistory = computed(() => store.getters['polls/userVoteHistory'])
    const loading = computed(() => store.getters['polls/loading'])
    const error = computed(() => store.getters['polls/error'])

    const cancellingVotes = ref(new Set())
    const pollsInfo = ref(new Map()) // 투표 정보 캐시

    const formatDate = (dateString) => {
      return new Date(dateString).toLocaleString('ko-KR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    const canCancelVote = (pollId) => {
      const pollInfo = pollsInfo.value.get(pollId)
      if (!pollInfo) return false

      const now = new Date()
      const endDate = new Date(pollInfo.end_date)

      return now < endDate && pollInfo.is_active
    }

    const fetchPollInfo = async (pollId) => {
      if (pollsInfo.value.has(pollId)) return

      try {
        const result = await store.dispatch('polls/fetchPoll', pollId)
        if (result.success) {
          pollsInfo.value.set(pollId, result.data)
        }
      } catch (error) {
        console.error('Failed to fetch poll info:', error)
      }
    }

    const confirmCancelVote = (voteId) => {
      if (confirm('정말로 이 투표를 취소하시겠습니까?')) {
        cancelVote(voteId)
      }
    }

    const cancelVote = async (voteId) => {
      cancellingVotes.value.add(voteId)

      try {
        const result = await store.dispatch('polls/cancelVote', voteId)

        if (result.success) {
          // 투표 기록 새로고침
          await store.dispatch('polls/fetchUserVoteHistory')
          alert(result.data.message || '투표가 취소되었습니다.')
        } else {
          alert(result.error || '투표 취소에 실패했습니다.')
        }
      } catch (error) {
        alert('투표 취소 중 오류가 발생했습니다.')
      } finally {
        cancellingVotes.value.delete(voteId)
      }
    }

    const fetchUserVoteHistory = async () => {
      await store.dispatch('polls/fetchUserVoteHistory')

      // 각 투표에 대한 정보를 가져옴
      const polls = voteHistory.value
      for (const vote of polls) {
        await fetchPollInfo(vote.poll_id)
      }
    }

    onMounted(() => {
      fetchUserVoteHistory()
    })

    return {
      voteHistory,
      loading,
      error,
      cancellingVotes,
      formatDate,
      canCancelVote,
      confirmCancelVote
    }
  }
}
</script>

<style scoped>
.my-votes {
  max-width: 800px;
  margin: 0 auto;
}

.my-votes h1 {
  margin-bottom: 2rem;
  color: #2c3e50;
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

.vote-history-list {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.vote-history-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  padding: 1.5rem;
}

.vote-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid #e9ecef;
}

.vote-header h3 {
  margin: 0;
  color: #2c3e50;
}

.vote-count {
  color: #6c757d;
  font-size: 0.875rem;
}

.voted-choices h4 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
  font-size: 1rem;
}

.choices-list {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 1.5rem;
}

.choice-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem;
  background: #f8f9fa;
  border-radius: 4px;
  border-left: 4px solid #007bff;
}

.choice-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  flex: 1;
}

.choice-text {
  font-weight: 500;
  color: #2c3e50;
}

.vote-time {
  color: #6c757d;
  font-size: 0.875rem;
}

.btn-sm {
  padding: 0.25rem 0.5rem;
  font-size: 0.875rem;
  border-radius: 0.2rem;
  border: none;
  cursor: pointer;
  transition: background-color 0.2s;
}

.btn-danger {
  background-color: #dc3545;
  color: white;
}

.btn-danger:hover:not(:disabled) {
  background-color: #c82333;
}

.btn-danger:disabled {
  background-color: #6c757d;
  cursor: not-allowed;
}

.spinner-sm {
  display: inline-block;
  width: 1rem;
  height: 1rem;
  border: 2px solid currentColor;
  border-right-color: transparent;
  border-radius: 50%;
  animation: spin 0.75s linear infinite;
  margin-right: 0.25rem;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.vote-actions {
  display: flex;
  justify-content: flex-end;
}

@media (max-width: 768px) {
  .vote-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }

  .choice-item {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }
}
</style>