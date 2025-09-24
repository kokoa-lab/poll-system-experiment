<template>
  <div class="register-container">
    <div class="register-card">
      <h2>회원가입</h2>

      <form @submit.prevent="handleRegister" class="register-form">
        <div class="form-group">
          <label for="username" class="form-label">사용자명 *</label>
          <input
            id="username"
            v-model="form.username"
            type="text"
            class="form-control"
            required
            placeholder="사용자명을 입력하세요"
          />
          <div v-if="errors.username" class="field-error">
            {{ errors.username[0] }}
          </div>
        </div>

        <div class="form-group">
          <label for="email" class="form-label">이메일 *</label>
          <input
            id="email"
            v-model="form.email"
            type="email"
            class="form-control"
            required
            placeholder="이메일을 입력하세요"
          />
          <div v-if="errors.email" class="field-error">
            {{ errors.email[0] }}
          </div>
        </div>

        <div class="row">
          <div class="col">
            <div class="form-group">
              <label for="first_name" class="form-label">이름</label>
              <input
                id="first_name"
                v-model="form.first_name"
                type="text"
                class="form-control"
                placeholder="이름"
              />
            </div>
          </div>
          <div class="col">
            <div class="form-group">
              <label for="last_name" class="form-label">성</label>
              <input
                id="last_name"
                v-model="form.last_name"
                type="text"
                class="form-control"
                placeholder="성"
              />
            </div>
          </div>
        </div>

        <div class="form-group">
          <label for="password" class="form-label">비밀번호 *</label>
          <input
            id="password"
            v-model="form.password"
            type="password"
            class="form-control"
            required
            placeholder="비밀번호를 입력하세요"
          />
          <div v-if="errors.password" class="field-error">
            {{ errors.password[0] }}
          </div>
        </div>

        <div class="form-group">
          <label for="password_confirm" class="form-label">비밀번호 확인 *</label>
          <input
            id="password_confirm"
            v-model="form.password_confirm"
            type="password"
            class="form-control"
            required
            placeholder="비밀번호를 다시 입력하세요"
          />
          <div v-if="errors.password_confirm" class="field-error">
            {{ errors.password_confirm[0] }}
          </div>
        </div>

        <div v-if="error" class="alert alert-danger">
          {{ error }}
        </div>

        <div v-if="success" class="alert alert-success">
          {{ success }}
        </div>

        <button
          type="submit"
          class="btn btn-primary btn-lg"
          :disabled="loading || !isFormValid"
        >
          <span v-if="loading" class="spinner"></span>
          회원가입
        </button>
      </form>

      <div class="register-footer">
        <p>이미 계정이 있으신가요?</p>
        <router-link to="/login" class="btn btn-secondary">로그인하기</router-link>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

export default {
  name: 'Register',
  setup() {
    const router = useRouter()

    const form = ref({
      username: '',
      email: '',
      first_name: '',
      last_name: '',
      password: '',
      password_confirm: ''
    })

    const loading = ref(false)
    const error = ref('')
    const success = ref('')
    const errors = ref({})

    const isFormValid = computed(() => {
      return form.value.username &&
             form.value.email &&
             form.value.password &&
             form.value.password_confirm &&
             form.value.password === form.value.password_confirm
    })

    const handleRegister = async () => {
      loading.value = true
      error.value = ''
      success.value = ''
      errors.value = {}

      try {
        const response = await axios.post('polls/auth/register/', form.value)

        if (response.data.success) {
          success.value = response.data.message

          // 2초 후 로그인 페이지로 이동
          setTimeout(() => {
            router.push('/login')
          }, 2000)
        } else {
          error.value = '회원가입에 실패했습니다.'
        }

      } catch (err) {
        if (err.response?.data?.errors) {
          errors.value = err.response.data.errors
          error.value = '입력 정보를 확인해주세요.'
        } else {
          error.value = err.response?.data?.message || '회원가입 중 오류가 발생했습니다.'
        }
      }

      loading.value = false
    }

    return {
      form,
      loading,
      error,
      success,
      errors,
      isFormValid,
      handleRegister
    }
  }
}
</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
  padding: 2rem;
}

.register-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  padding: 2rem;
  width: 100%;
  max-width: 500px;
}

.register-card h2 {
  text-align: center;
  margin-bottom: 2rem;
  color: #2c3e50;
}

.register-form {
  margin-bottom: 2rem;
}

.field-error {
  color: #dc3545;
  font-size: 0.875rem;
  margin-top: 0.25rem;
}

.register-footer {
  text-align: center;
  border-top: 1px solid #e9ecef;
  padding-top: 1.5rem;
}

.register-footer p {
  margin: 0 0 1rem 0;
  color: #6c757d;
}

.btn-lg {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.btn-secondary {
  background-color: #6c757d;
  color: white;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: background-color 0.2s;
}

.btn-secondary:hover {
  background-color: #545b62;
  text-decoration: none;
  color: white;
}

@media (max-width: 768px) {
  .register-container {
    padding: 1rem;
  }

  .register-card {
    padding: 1.5rem;
  }

  .row {
    flex-direction: column;
  }
}
</style>