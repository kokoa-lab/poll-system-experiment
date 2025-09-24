<template>
  <div id="app">
    <nav class="navbar">
      <div class="nav-brand">
        <h1>투표 시스템</h1>
      </div>
      <div class="nav-menu" v-if="isAuthenticated">
        <router-link to="/" class="nav-link">투표 목록</router-link>
        <router-link to="/my-votes" class="nav-link">내 투표 기록</router-link>
        <button @click="logout" class="nav-link logout-btn">로그아웃</button>
      </div>
    </nav>

    <main class="main-content">
      <router-view/>
    </main>
  </div>
</template>

<script>
import { computed } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'

export default {
  name: 'App',
  setup() {
    const store = useStore()
    const router = useRouter()

    const isAuthenticated = computed(() => store.getters['auth/isAuthenticated'])

    const logout = async () => {
      await store.dispatch('auth/logout')
      router.push('/login')
    }

    // 앱 시작 시 토큰 확인
    store.dispatch('auth/checkAuth')

    return {
      isAuthenticated,
      logout
    }
  }
}
</script>

<style>
#app {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
  min-height: 100vh;
}

.navbar {
  background-color: #2c3e50;
  color: white;
  padding: 1rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.nav-brand h1 {
  margin: 0;
  font-size: 1.5rem;
}

.nav-menu {
  display: flex;
  gap: 1rem;
}

.nav-link {
  color: white;
  text-decoration: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  transition: background-color 0.2s;
}

.nav-link:hover,
.nav-link.router-link-active {
  background-color: rgba(255, 255, 255, 0.1);
}

.logout-btn {
  background: none;
  border: none;
  cursor: pointer;
  font-size: inherit;
}

.main-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}
</style>