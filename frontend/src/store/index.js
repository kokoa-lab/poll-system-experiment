import { createStore } from 'vuex'
import auth from './modules/auth'
import polls from './modules/polls'

export default createStore({
  modules: {
    auth,
    polls
  }
})