import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import AnonymousUser


class PollListConsumer(AsyncWebsocketConsumer):
    """투표 목록 실시간 업데이트를 위한 WebSocket 컨슈머"""

    async def connect(self):
        self.group_name = 'poll_list'

        # 인증 확인
        user = self.scope.get('user')
        if isinstance(user, AnonymousUser):
            await self.close()
            return

        # 그룹에 조인
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        # 그룹에서 제거
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        """클라이언트로부터 메시지 수신"""
        try:
            text_data_json = json.loads(text_data)
            message_type = text_data_json.get('type')

            if message_type == 'ping':
                await self.send(text_data=json.dumps({
                    'type': 'pong',
                    'timestamp': text_data_json.get('timestamp')
                }))

        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': '잘못된 JSON 형식입니다.'
            }))

    async def poll_created(self, event):
        """새 투표 생성 이벤트 처리"""
        await self.send(text_data=json.dumps({
            'type': 'poll_created',
            'poll': event['poll_data']
        }))

    async def poll_updated(self, event):
        """투표 업데이트 이벤트 처리"""
        await self.send(text_data=json.dumps({
            'type': 'poll_updated',
            'poll': event['poll_data']
        }))

    async def poll_stats_update(self, event):
        """투표 통계 업데이트 이벤트 처리"""
        await self.send(text_data=json.dumps({
            'type': 'poll_stats_update',
            'poll_id': event['poll_id'],
            'stats': event['stats']
        }))