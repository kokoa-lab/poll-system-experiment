import { createRouter, createWebHistory } from 'vue-router'
import store from '../store'

// 컴포넌트 지연 로딩
const Home = () => import('../views/Home.vue')
const Login = () => import('../views/Login.vue')
const Register = () => import('../views/Register.vue')
const PollDetail = () => import('../views/PollDetail.vue')
const MyVotes = () => import('../views/MyVotes.vue')
const CreatePoll = () => import('../views/CreatePoll.vue')

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    meta: { requiresAuth: true }
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresGuest: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { requiresGuest: true }
  },
  {
    path: '/poll/:id',
    name: 'PollDetail',
    component: PollDetail,
    meta: { requiresAuth: true },
    props: true
  },
  {
    path: '/my-votes',
    name: 'MyVotes',
    component: MyVotes,
    meta: { requiresAuth: true }
  },
  {
    path: '/create-poll',
    name: 'CreatePoll',
    component: CreatePoll,
    meta: { requiresAuth: true }
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 네비게이션 가드
router.beforeEach((to, from, next) => {
  const isAuthenticated = store.getters['auth/isAuthenticated']

  if (to.meta.requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (to.meta.requiresGuest && isAuthenticated) {
    next('/')
  } else {
    next()
  }
})

export default router