<template>
  <div class="poll-detail">
    <div v-if="loading" class="loading">
      <div class="spinner"></div>
      투표 정보를 불러오는 중...
    </div>

    <div v-else-if="error" class="alert alert-danger">
      {{ error }}
      <button @click="fetchPoll" class="btn btn-sm btn-secondary">다시 시도</button>
    </div>

    <div v-else-if="poll" class="poll-content">
      <!-- 투표 헤더 -->
      <div class="poll-header">
        <div class="poll-title-section">
          <h1>{{ poll.title }}</h1>
          <span class="poll-type-badge" :class="poll.poll_type">
            {{ poll.poll_type === 'yes_no' ? '찬반투표' : '객관식투표' }}
          </span>
        </div>

        <div class="poll-meta">
          <div class="meta-item">
            <strong>시작:</strong> {{ formatDate(poll.start_date) }}
          </div>
          <div class="meta-item">
            <strong>종료:</strong> {{ formatDate(poll.end_date) }}
          </div>
          <div class="meta-item">
            <strong>최대 투표 횟수:</strong> {{ poll.max_votes_per_user }}회
          </div>
        </div>

        <div class="poll-status">
          <span
            class="status-badge"
            :class="pollStatus.class"
          >
            {{ pollStatus.text }}
          </span>
        </div>
      </div>

      <!-- 투표 설명 -->
      <div v-if="poll.description" class="poll-description">
        <p>{{ poll.description }}</p>
      </div>

      <!-- 사용자 투표 상태 -->
      <div v-if="userStatus" class="user-status-card">
        <h3>내 투표 현황</h3>
        <div class="status-info">
          <div class="status-item">
            <strong>투표 횟수:</strong> {{ userStatus.vote_count }} / {{ userStatus.max_votes_per_user }}
          </div>
          <div class="status-item">
            <strong>남은 투표:</strong> {{ userStatus.remaining_votes }}회
          </div>
        </div>

        <div v-if="userStatus.voted_choices.length > 0" class="voted-choices">
          <h4>선택한 항목:</h4>
          <div class="voted-list">
            <div
              v-for="choice in userStatus.voted_choices"
              :key="choice.choice_id"
              class="voted-item"
            >
              <div class="voted-item-info">
                <span class="voted-choice-text">{{ choice.choice_text }}</span>
                <small>({{ formatDate(choice.voted_at) }})</small>
              </div>
              <button
                v-if="pollStatus.class === 'active'"
                @click="confirmCancelVote(choice.vote_id)"
                class="btn btn-sm btn-danger"
                :disabled="cancellingVotes.has(choice.vote_id)"
              >
                <span v-if="cancellingVotes.has(choice.vote_id)" class="spinner-sm"></span>
                취소
              </button>
            </div>
          </div>
        </div>
      </div>

      <!-- 투표 선택지 -->
      <div class="choices-section">
        <h3>투표 선택지</h3>

        <div v-if="!canVote" class="vote-disabled-notice">
          <div v-if="pollStatus.class === 'ended'" class="alert alert-info">
            이 투표는 종료되었습니다.
          </div>
          <div v-else-if="pollStatus.class === 'pending'" class="alert alert-warning">
            아직 투표 시작 시간이 아닙니다.
          </div>
          <div v-else-if="!userStatus?.can_vote" class="alert alert-warning">
            최대 투표 횟수에 도달했습니다.
          </div>
        </div>

        <div class="choices-list">
          <div
            v-for="choice in poll.choices"
            :key="choice.id"
            class="choice-item"
            :class="{
              'can-vote': canVote,
              'voted': isChoiceVoted(choice.id),
              'voting': votingChoiceId === choice.id
            }"
            @click="canVote && voteOnChoice(choice.id)"
          >
            <div class="choice-content">
              <div class="choice-text">{{ choice.text }}</div>

              <div v-if="poll.show_vote_counts" class="choice-stats">
                <div class="vote-count">{{ choice.vote_count }}표</div>
                <div class="vote-percentage">{{ choice.vote_percentage }}%</div>
              </div>
            </div>

            <div v-if="poll.show_vote_counts" class="choice-progress">
              <div
                class="progress-bar"
                :style="{ width: choice.vote_percentage + '%' }"
              ></div>
            </div>

            <div v-if="votingChoiceId === choice.id" class="voting-spinner">
              <div class="spinner"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- 투표 통계 -->
      <div v-if="poll.show_real_time_results" class="statistics-section">
        <h3>투표 통계</h3>
        <div class="stats-summary">
          <div class="stat-item">
            <strong>{{ poll.total_votes }}</strong>
            <span>총 투표 수</span>
          </div>
          <div class="stat-item">
            <strong>{{ poll.total_participants }}</strong>
            <span>참여자 수</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 투표 결과 확인 모달 -->
    <div v-if="showVoteResult" class="modal-overlay" @click="closeVoteResult">
      <div class="modal-content" @click.stop>
        <h3>투표 결과</h3>
        <div v-if="voteResult.success" class="alert alert-success">
          {{ voteResult.message }}
        </div>
        <div v-else class="alert alert-danger">
          {{ voteResult.error }}
        </div>
        <button @click="closeVoteResult" class="btn btn-primary">확인</button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useStore } from 'vuex'
import { useRoute } from 'vue-router'
import { usePollWebSocket } from '../composables/useWebSocket'

export default {
  name: 'PollDetail',
  setup() {
    const store = useStore()
    const route = useRoute()

    const pollId = computed(() => parseInt(route.params.id))
    const poll = computed(() => store.getters['polls/currentPoll'])
    const loading = computed(() => store.getters['polls/loading'])
    const error = computed(() => store.getters['polls/error'])

    const userStatus = ref(null)
    const votingChoiceId = ref(null)
    const showVoteResult = ref(false)
    const voteResult = ref({})
    const refreshInterval = ref(null)
    const cancellingVotes = ref(new Set())

    // WebSocket 연결
    const { isConnected, requestStatistics } = usePollWebSocket(pollId.value)

    const pollStatus = computed(() => {
      if (!poll.value) return { text: '', class: '' }

      const now = new Date()
      const start = new Date(poll.value.start_date)
      const end = new Date(poll.value.end_date)

      if (now < start) {
        return { text: '시작 전', class: 'pending' }
      } else if (now > end) {
        return { text: '종료됨', class: 'ended' }
      } else {
        return { text: '진행 중', class: 'active' }
      }
    })

    const canVote = computed(() => {
      return pollStatus.value.class === 'active' &&
             userStatus.value?.can_vote
    })

    const fetchPoll = async () => {
      await store.dispatch('polls/fetchPoll', pollId.value)
    }

    const fetchUserStatus = async () => {
      const result = await store.dispatch('polls/fetchUserPollStatus', pollId.value)
      if (result.success) {
        userStatus.value = result.data
      }
    }

    const voteOnChoice = async (choiceId) => {
      if (!canVote.value || votingChoiceId.value) return

      votingChoiceId.value = choiceId

      const result = await store.dispatch('polls/voteOnPoll', {
        pollId: pollId.value,
        choiceId
      })

      if (result.success) {
        // 비동기 투표 처리 결과 확인
        await checkVoteResult(result.data.task_id)
      } else {
        voteResult.value = result
        showVoteResult.value = true
        votingChoiceId.value = null
      }
    }

    const checkVoteResult = async (taskId, maxAttempts = 10) => {
      let attempts = 0

      const check = async () => {
        attempts++
        const result = await store.dispatch('polls/checkVoteResult', taskId)

        if (result.success) {
          if (result.data.status === 'completed') {
            voteResult.value = result.data.result
            showVoteResult.value = true
            votingChoiceId.value = null

            // 투표 완료 후 데이터 새로고침
            if (result.data.result.success) {
              await fetchPoll()
              await fetchUserStatus()
            }
          } else if (attempts < maxAttempts) {
            setTimeout(check, 1000) // 1초 후 다시 확인
          } else {
            voteResult.value = {
              success: false,
              error: '투표 처리 시간이 초과되었습니다.'
            }
            showVoteResult.value = true
            votingChoiceId.value = null
          }
        } else {
          voteResult.value = result
          showVoteResult.value = true
          votingChoiceId.value = null
        }
      }

      await check()
    }

    const closeVoteResult = () => {
      showVoteResult.value = false
      voteResult.value = {}
    }

    const isChoiceVoted = (choiceId) => {
      return userStatus.value?.voted_choices.some(
        choice => choice.choice_id === choiceId
      )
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

    const refreshData = async () => {
      if (poll.value?.show_real_time_results) {
        await fetchPoll()
        await fetchUserStatus()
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
          // 투표 취소 후 데이터 새로고침
          await fetchPoll()
          await fetchUserStatus()

          voteResult.value = {
            success: true,
            message: result.data.message || '투표가 취소되었습니다.'
          }
          showVoteResult.value = true
        } else {
          voteResult.value = {
            success: false,
            error: result.error || '투표 취소에 실패했습니다.'
          }
          showVoteResult.value = true
        }
      } catch (error) {
        voteResult.value = {
          success: false,
          error: '투표 취소 중 오류가 발생했습니다.'
        }
        showVoteResult.value = true
      } finally {
        cancellingVotes.value.delete(voteId)
      }
    }

    onMounted(async () => {
      await fetchPoll()
      await fetchUserStatus()

      // WebSocket을 통한 실시간 업데이트로 대체
      // 폴링 방식은 WebSocket이 연결되지 않은 경우에만 사용
      if (poll.value?.show_real_time_results && !isConnected.value) {
        refreshInterval.value = setInterval(refreshData, 30000)
      }
    })

    onUnmounted(() => {
      if (refreshInterval.value) {
        clearInterval(refreshInterval.value)
      }
    })

    return {
      poll,
      loading,
      error,
      userStatus,
      votingChoiceId,
      showVoteResult,
      voteResult,
      pollStatus,
      canVote,
      cancellingVotes,
      fetchPoll,
      voteOnChoice,
      closeVoteResult,
      isChoiceVoted,
      formatDate,
      isConnected,
      confirmCancelVote
    }
  }
}
</script>

<style scoped>
.poll-detail {
  max-width: 800px;
  margin: 0 auto;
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

.poll-header {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  padding: 2rem;
  margin-bottom: 2rem;
}

.poll-title-section {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.poll-title-section h1 {
  margin: 0;
  color: #2c3e50;
  flex: 1;
}

.poll-type-badge {
  padding: 0.5rem 1rem;
  border-radius: 4px;
  font-size: 0.875rem;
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

.poll-meta {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}

.meta-item {
  color: #6c757d;
}

.meta-item strong {
  color: #2c3e50;
}

.poll-status {
  display: flex;
  justify-content: flex-end;
}

.status-badge {
  padding: 0.5rem 1rem;
  border-radius: 4px;
  font-size: 0.875rem;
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

.poll-description {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  padding: 1.5rem;
  margin-bottom: 2rem;
}

.user-status-card {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 1.5rem;
  margin-bottom: 2rem;
  border-left: 4px solid #007bff;
}

.user-status-card h3 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
}

.status-info {
  display: flex;
  gap: 2rem;
  margin-bottom: 1rem;
}

.status-item {
  color: #6c757d;
}

.status-item strong {
  color: #2c3e50;
}

.voted-choices h4 {
  margin: 1rem 0 0.5rem 0;
  color: #2c3e50;
}

.voted-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.voted-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem;
  background: white;
  border-radius: 4px;
  font-weight: 500;
}

.voted-item-info {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  flex: 1;
}

.voted-choice-text {
  font-weight: 500;
  color: #2c3e50;
}

.voted-item small {
  color: #6c757d;
  font-weight: normal;
}

.btn-danger {
  background-color: #dc3545;
  color: white;
  border: 1px solid #dc3545;
  padding: 0.25rem 0.5rem;
  font-size: 0.875rem;
  border-radius: 0.2rem;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-danger:hover:not(:disabled) {
  background-color: #c82333;
  border-color: #bd2130;
}

.btn-danger:disabled {
  background-color: #6c757d;
  border-color: #6c757d;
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

.choices-section {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  padding: 2rem;
  margin-bottom: 2rem;
}

.choices-section h3 {
  margin: 0 0 1.5rem 0;
  color: #2c3e50;
}

.vote-disabled-notice {
  margin-bottom: 1.5rem;
}

.choices-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.choice-item {
  border: 2px solid #e9ecef;
  border-radius: 8px;
  padding: 1.5rem;
  transition: all 0.2s;
  position: relative;
  overflow: hidden;
}

.choice-item.can-vote {
  cursor: pointer;
}

.choice-item.can-vote:hover {
  border-color: #007bff;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.choice-item.voted {
  border-color: #28a745;
  background-color: #f8fff9;
}

.choice-item.voting {
  border-color: #ffc107;
  background-color: #fffbf0;
}

.choice-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}

.choice-text {
  font-size: 1.125rem;
  font-weight: 500;
  color: #2c3e50;
}

.choice-stats {
  display: flex;
  gap: 1rem;
  color: #6c757d;
  font-size: 0.875rem;
}

.vote-count {
  font-weight: 500;
}

.choice-progress {
  height: 4px;
  background-color: #e9ecef;
  border-radius: 2px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  background-color: #007bff;
  transition: width 0.6s ease;
}

.voting-spinner {
  position: absolute;
  top: 50%;
  right: 1rem;
  transform: translateY(-50%);
}

.statistics-section {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  padding: 2rem;
}

.statistics-section h3 {
  margin: 0 0 1.5rem 0;
  color: #2c3e50;
}

.stats-summary {
  display: flex;
  gap: 3rem;
  justify-content: center;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.stat-item strong {
  font-size: 2rem;
  color: #007bff;
  margin-bottom: 0.5rem;
}

.stat-item span {
  color: #6c757d;
  font-size: 0.875rem;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 8px;
  padding: 2rem;
  max-width: 500px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content h3 {
  margin: 0 0 1rem 0;
  color: #2c3e50;
}

@media (max-width: 768px) {
  .poll-title-section {
    flex-direction: column;
    gap: 0.5rem;
  }

  .poll-meta {
    grid-template-columns: 1fr;
  }

  .status-info {
    flex-direction: column;
    gap: 0.5rem;
  }

  .choice-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }

  .stats-summary {
    gap: 2rem;
  }
}
</style>