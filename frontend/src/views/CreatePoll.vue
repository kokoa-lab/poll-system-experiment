<template>
  <div class="create-poll">
    <h1>새 투표 만들기</h1>

    <form @submit.prevent="handleSubmit" class="poll-form">
      <!-- 기본 정보 -->
      <div class="form-section">
        <h3>기본 정보</h3>

        <div class="form-group">
          <label for="title" class="form-label">투표 제목 *</label>
          <input
            id="title"
            v-model="form.title"
            type="text"
            class="form-control"
            required
          />
        </div>

        <div class="form-group">
          <label for="description" class="form-label">투표 설명</label>
          <textarea
            id="description"
            v-model="form.description"
            class="form-control"
            rows="3"
            placeholder="투표에 대한 설명을 입력하세요 (선택사항)"
          ></textarea>
        </div>

        <div class="form-group">
          <label for="poll_type" class="form-label">투표 유형 *</label>
          <select
            id="poll_type"
            v-model="form.poll_type"
            class="form-control"
            required
          >
            <option value="">유형을 선택하세요</option>
            <option value="yes_no">찬반투표 (2개 선택지)</option>
            <option value="multiple_choice">객관식투표 (여러 선택지)</option>
          </select>
        </div>
      </div>

      <!-- 투표 설정 -->
      <div class="form-section">
        <h3>투표 설정</h3>

        <div class="form-group">
          <label for="max_votes_per_user" class="form-label">사용자당 최대 투표 횟수</label>
          <input
            id="max_votes_per_user"
            v-model.number="form.max_votes_per_user"
            type="number"
            min="1"
            max="10"
            class="form-control"
          />
        </div>

        <div class="form-group">
          <label class="form-check">
            <input
              v-model="form.allow_multiple_same_choice"
              type="checkbox"
              class="form-check-input"
            />
            같은 선택지를 여러 번 선택할 수 있도록 허용
          </label>
        </div>

        <div class="form-group">
          <label class="form-check">
            <input
              v-model="form.show_real_time_results"
              type="checkbox"
              class="form-check-input"
            />
            실시간 결과 공개
          </label>
        </div>

        <div class="form-group">
          <label class="form-check">
            <input
              v-model="form.show_vote_counts"
              type="checkbox"
              class="form-check-input"
            />
            투표 수 공개
          </label>
        </div>
      </div>

      <!-- 투표 기간 -->
      <div class="form-section">
        <h3>투표 기간</h3>

        <div class="row">
          <div class="col">
            <div class="form-group">
              <label for="start_date" class="form-label">시작일시 *</label>
              <input
                id="start_date"
                v-model="form.start_date"
                type="datetime-local"
                class="form-control"
                required
              />
            </div>
          </div>
          <div class="col">
            <div class="form-group">
              <label for="end_date" class="form-label">종료일시 *</label>
              <input
                id="end_date"
                v-model="form.end_date"
                type="datetime-local"
                class="form-control"
                required
              />
            </div>
          </div>
        </div>
      </div>

      <!-- 선택지 -->
      <div class="form-section">
        <h3>선택지</h3>

        <div
          v-for="(choice, index) in form.choices"
          :key="index"
          class="choice-input-group"
        >
          <div class="choice-input">
            <label :for="`choice-${index}`" class="form-label">
              선택지 {{ index + 1 }}
            </label>
            <div class="input-group">
              <input
                :id="`choice-${index}`"
                v-model="choice.text"
                type="text"
                class="form-control"
                :placeholder="`선택지 ${index + 1}`"
                required
              />
              <button
                v-if="form.choices.length > 2"
                type="button"
                @click="removeChoice(index)"
                class="btn btn-danger btn-sm"
              >
                삭제
              </button>
            </div>
          </div>
        </div>

        <button
          v-if="form.poll_type === 'multiple_choice' && form.choices.length < 10"
          type="button"
          @click="addChoice"
          class="btn btn-secondary"
        >
          선택지 추가
        </button>
      </div>

      <!-- 오류 메시지 -->
      <div v-if="error" class="alert alert-danger">
        {{ error }}
      </div>

      <!-- 제출 버튼 -->
      <div class="form-actions">
        <router-link to="/" class="btn btn-secondary">취소</router-link>
        <button
          type="submit"
          class="btn btn-primary"
          :disabled="loading || !isFormValid"
        >
          <span v-if="loading" class="spinner"></span>
          투표 만들기
        </button>
      </div>
    </form>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'

export default {
  name: 'CreatePoll',
  setup() {
    const store = useStore()
    const router = useRouter()

    const form = ref({
      title: '',
      description: '',
      poll_type: '',
      max_votes_per_user: 1,
      allow_multiple_same_choice: false,
      show_real_time_results: true,
      show_vote_counts: true,
      start_date: '',
      end_date: '',
      choices: [
        { text: '', order: 0 },
        { text: '', order: 1 }
      ]
    })

    const loading = ref(false)
    const error = ref('')

    const isFormValid = computed(() => {
      return form.value.title &&
             form.value.poll_type &&
             form.value.start_date &&
             form.value.end_date &&
             form.value.choices.every(choice => choice.text.trim()) &&
             new Date(form.value.start_date) < new Date(form.value.end_date)
    })

    // 투표 유형이 변경될 때 선택지 조정
    watch(() => form.value.poll_type, (newType) => {
      if (newType === 'yes_no') {
        form.value.choices = [
          { text: '찬성', order: 0 },
          { text: '반대', order: 1 }
        ]
      } else if (newType === 'multiple_choice') {
        form.value.choices = [
          { text: '', order: 0 },
          { text: '', order: 1 }
        ]
      }
    })

    const addChoice = () => {
      if (form.value.choices.length < 10) {
        form.value.choices.push({
          text: '',
          order: form.value.choices.length
        })
      }
    }

    const removeChoice = (index) => {
      if (form.value.choices.length > 2) {
        form.value.choices.splice(index, 1)
        // 순서 재정렬
        form.value.choices.forEach((choice, idx) => {
          choice.order = idx
        })
      }
    }

    const handleSubmit = async () => {
      if (!isFormValid.value) return

      loading.value = true
      error.value = ''

      // 빈 선택지 제거
      const filteredChoices = form.value.choices.filter(choice => choice.text.trim())

      const pollData = {
        ...form.value,
        choices: filteredChoices
      }

      const result = await store.dispatch('polls/createPoll', pollData)

      if (result.success) {
        router.push(`/poll/${result.data.id}`)
      } else {
        error.value = result.error
      }

      loading.value = false
    }

    // 현재 시간을 기본값으로 설정
    const now = new Date()
    const tomorrow = new Date(now.getTime() + 24 * 60 * 60 * 1000)

    form.value.start_date = now.toISOString().slice(0, 16)
    form.value.end_date = tomorrow.toISOString().slice(0, 16)

    return {
      form,
      loading,
      error,
      isFormValid,
      addChoice,
      removeChoice,
      handleSubmit
    }
  }
}
</script>

<style scoped>
.create-poll {
  max-width: 800px;
  margin: 0 auto;
}

.create-poll h1 {
  margin-bottom: 2rem;
  color: #2c3e50;
}

.poll-form {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  padding: 2rem;
}

.form-section {
  margin-bottom: 2rem;
  padding-bottom: 2rem;
  border-bottom: 1px solid #e9ecef;
}

.form-section:last-of-type {
  border-bottom: none;
}

.form-section h3 {
  margin: 0 0 1.5rem 0;
  color: #2c3e50;
  font-size: 1.25rem;
}

.choice-input-group {
  margin-bottom: 1rem;
}

.choice-input-group:last-child {
  margin-bottom: 1.5rem;
}

.input-group {
  display: flex;
  gap: 0.5rem;
}

.input-group .form-control {
  flex: 1;
}

.form-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 2rem;
  padding-top: 2rem;
  border-top: 1px solid #e9ecef;
}

.btn {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

@media (max-width: 768px) {
  .create-poll {
    padding: 1rem;
  }

  .poll-form {
    padding: 1.5rem;
  }

  .row {
    flex-direction: column;
  }

  .form-actions {
    flex-direction: column;
  }

  .input-group {
    flex-direction: column;
  }
}
</style>