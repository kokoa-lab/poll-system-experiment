import { ref, onMounted, onUnmounted } from 'vue'
import { useStore } from 'vuex'

export function useWebSocket(url) {
  const store = useStore()
  const socket = ref(null)
  const isConnected = ref(false)
  const reconnectAttempts = ref(0)
  const maxReconnectAttempts = 5
  const reconnectInterval = ref(null)

  const connect = () => {
    try {
      const token = localStorage.getItem('access_token')
      if (!token) {
        console.error('WebSocket: No access token found')
        return
      }

      // WebSocket URL 구성
      const wsUrl = `ws://localhost:8000${url}?token=${token}`
      socket.value = new WebSocket(wsUrl)

      socket.value.onopen = () => {
        console.log('WebSocket connected')
        isConnected.value = true
        reconnectAttempts.value = 0

        // 연결 확인을 위한 핑
        sendMessage({ type: 'ping', timestamp: Date.now() })
      }

      socket.value.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          handleMessage(data)
        } catch (error) {
          console.error('WebSocket message parse error:', error)
        }
      }

      socket.value.onclose = (event) => {
        console.log('WebSocket disconnected:', event.code, event.reason)
        isConnected.value = false

        // 의도적으로 닫은 경우가 아니면 재연결 시도
        if (event.code !== 1000 && reconnectAttempts.value < maxReconnectAttempts) {
          setTimeout(() => {
            reconnectAttempts.value++
            console.log(`WebSocket reconnect attempt ${reconnectAttempts.value}`)
            connect()
          }, 1000 * Math.pow(2, reconnectAttempts.value)) // 지수 백오프
        }
      }

      socket.value.onerror = (error) => {
        console.error('WebSocket error:', error)
      }

    } catch (error) {
      console.error('WebSocket connection error:', error)
    }
  }

  const disconnect = () => {
    if (socket.value) {
      socket.value.close(1000, 'Client disconnect')
      socket.value = null
    }
    if (reconnectInterval.value) {
      clearInterval(reconnectInterval.value)
    }
  }

  const sendMessage = (message) => {
    if (socket.value && isConnected.value) {
      try {
        socket.value.send(JSON.stringify(message))
      } catch (error) {
        console.error('WebSocket send error:', error)
      }
    }
  }

  const handleMessage = (data) => {
    switch (data.type) {
      case 'pong':
        // 핑-퐁 응답 처리
        break

      case 'statistics_update':
        // 투표 통계 업데이트
        if (data.statistics) {
          store.dispatch('polls/updatePollStats', {
            pollId: data.statistics.poll_id,
            stats: data.statistics
          })
        }
        break

      case 'vote_cast':
        // 새로운 투표 참여 알림
        store.dispatch('polls/updatePollStats', {
          pollId: data.poll_id,
          stats: {
            total_votes: data.total_votes,
            total_participants: data.total_participants
          }
        })
        break

      case 'poll_created':
        // 새 투표 생성 알림
        store.dispatch('polls/fetchPolls')
        break

      case 'poll_updated':
        // 투표 업데이트 알림
        store.dispatch('polls/fetchPolls')
        break

      case 'poll_stats_update':
        // 투표 목록에서 통계 업데이트
        store.dispatch('polls/updatePollStats', {
          pollId: data.poll_id,
          stats: data.stats
        })
        break

      case 'error':
        console.error('WebSocket error message:', data.message)
        break

      default:
        console.log('Unknown WebSocket message type:', data.type)
    }
  }

  const requestStatistics = () => {
    sendMessage({ type: 'request_statistics' })
  }

  // 정기적으로 연결 상태 확인
  const startHeartbeat = () => {
    reconnectInterval.value = setInterval(() => {
      if (isConnected.value) {
        sendMessage({ type: 'ping', timestamp: Date.now() })
      }
    }, 30000) // 30초마다 핑
  }

  onMounted(() => {
    connect()
    startHeartbeat()
  })

  onUnmounted(() => {
    disconnect()
  })

  return {
    isConnected,
    connect,
    disconnect,
    sendMessage,
    requestStatistics
  }
}

// 투표 상세 페이지용 WebSocket 훅
export function usePollWebSocket(pollId) {
  return useWebSocket(`/ws/poll/${pollId}/`)
}

// 투표 목록 페이지용 WebSocket 훅
export function usePollListWebSocket() {
  return useWebSocket('/ws/polls/')
}