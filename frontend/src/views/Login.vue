<template>
  <div class="login-container">
    <div class="login-card">
      <h2>로그인</h2>

      <form @submit.prevent="handleLogin" class="login-form">
        <div class="form-group">
          <label for="username" class="form-label">사용자명</label>
          <input
            id="username"
            v-model="credentials.username"
            type="text"
            class="form-control"
            required
          />
        </div>

        <div class="form-group">
          <label for="password" class="form-label">비밀번호</label>
          <input
            id="password"
            v-model="credentials.password"
            type="password"
            class="form-control"
            required
          />
        </div>

        <div v-if="error" class="alert alert-danger">
          {{ error }}
        </div>

        <button
          type="submit"
          class="btn btn-primary btn-lg"
          :disabled="loading"
        >
          <span v-if="loading" class="spinner"></span>
          로그인
        </button>
      </form>

      <div class="login-footer">
        <p>계정이 없으신가요?</p>
        <router-link to="/register" class="btn btn-secondary">회원가입하기</router-link>
        <div class="divider"></div>
        <p><small>관리자 계정은 Django Admin에서 생성하실 수 있습니다.</small></p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'

export default {
  name: 'Login',
  setup() {
    const store = useStore()
    const router = useRouter()

    const credentials = ref({
      username: '',
      password: ''
    })

    const loading = ref(false)
    const error = ref('')

    const handleLogin = async () => {
      loading.value = true
      error.value = ''

      const result = await store.dispatch('auth/login', credentials.value)

      if (result.success) {
        router.push('/')
      } else {
        error.value = result.error
      }

      loading.value = false
    }

    return {
      credentials,
      loading,
      error,
      handleLogin
    }
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 80vh;
  padding: 2rem;
}

.login-card {
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  padding: 2rem;
  width: 100%;
  max-width: 400px;
}

.login-card h2 {
  text-align: center;
  margin-bottom: 2rem;
  color: #2c3e50;
}

.login-form {
  margin-bottom: 2rem;
}

.login-footer {
  text-align: center;
  color: #6c757d;
}

.login-footer p {
  margin: 0.5rem 0;
}

.btn-lg {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
}

.btn-secondary {
  background-color: #6c757d;
  color: white;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: background-color 0.2s;
  display: inline-block;
  margin-bottom: 1rem;
}

.btn-secondary:hover {
  background-color: #545b62;
  text-decoration: none;
  color: white;
}

.divider {
  height: 1px;
  background-color: #e9ecef;
  margin: 1rem 0;
}
</style>