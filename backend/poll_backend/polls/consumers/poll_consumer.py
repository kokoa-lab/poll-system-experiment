import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
import redis
from ..models import Poll


class PollConsumer(AsyncWebsocketConsumer):
    """투표 실시간 업데이트를 위한 WebSocket 컨슈머"""

    async def connect(self):
        self.poll_id = self.scope['url_route']['kwargs']['poll_id']
        self.poll_group_name = f'poll_{self.poll_id}'

        # 인증 확인
        user = self.scope.get('user')
        if isinstance(user, AnonymousUser):
            await self.close()
            return

        # 투표 존재 여부 확인
        poll_exists = await self.check_poll_exists(self.poll_id)
        if not poll_exists:
            await self.close()
            return

        # 그룹에 조인
        await self.channel_layer.group_add(
            self.poll_group_name,
            self.channel_name
        )

        await self.accept()

        # 연결 시 현재 통계 전송
        await self.send_current_statistics()

    async def disconnect(self, close_code):
        # 그룹에서 제거
        await self.channel_layer.group_discard(
            self.poll_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        """클라이언트로부터 메시지 수신"""
        try:
            text_data_json = json.loads(text_data)
            message_type = text_data_json.get('type')

            if message_type == 'request_statistics':
                await self.send_current_statistics()
            elif message_type == 'ping':
                await self.send(text_data=json.dumps({
                    'type': 'pong',
                    'timestamp': text_data_json.get('timestamp')
                }))

        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': '잘못된 JSON 형식입니다.'
            }))

    async def poll_update(self, event):
        """투표 업데이트 이벤트 처리"""
        await self.send(text_data=json.dumps(event['data']))

    async def vote_cast(self, event):
        """투표 참여 이벤트 처리"""
        await self.send(text_data=json.dumps({
            'type': 'vote_cast',
            'poll_id': event['poll_id'],
            'choice_id': event['choice_id'],
            'new_count': event['new_count'],
            'total_votes': event['total_votes'],
            'total_participants': event['total_participants']
        }))

    async def statistics_update(self, event):
        """통계 업데이트 이벤트 처리"""
        await self.send(text_data=json.dumps({
            'type': 'statistics_update',
            'statistics': event['statistics']
        }))

    @database_sync_to_async
    def check_poll_exists(self, poll_id):
        """투표 존재 여부 확인"""
        try:
            Poll.objects.get(id=poll_id, is_active=True)
            return True
        except Poll.DoesNotExist:
            return False

    async def send_current_statistics(self):
        """현재 투표 통계 전송"""
        try:
            # Redis에서 캐시된 통계 조회
            redis_client = redis.Redis.from_url('redis://redis:6379/0')
            stats_key = f"poll_stats:{self.poll_id}"
            cached_stats = redis_client.get(stats_key)

            if cached_stats:
                stats_data = json.loads(cached_stats)
                await self.send(text_data=json.dumps({
                    'type': 'statistics_update',
                    'statistics': stats_data
                }))
            else:
                # 캐시가 없으면 DB에서 조회
                poll_data = await self.get_poll_statistics()
                if poll_data:
                    await self.send(text_data=json.dumps({
                        'type': 'statistics_update',
                        'statistics': poll_data
                    }))

        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': f'통계를 불러오는 중 오류가 발생했습니다: {str(e)}'
            }))

    @database_sync_to_async
    def get_poll_statistics(self):
        """DB에서 투표 통계 조회"""
        try:
            poll = Poll.objects.get(id=self.poll_id)

            choices_stats = []
            for choice in poll.choices.all():
                choices_stats.append({
                    'choice_id': choice.id,
                    'choice_text': choice.text,
                    'vote_count': choice.vote_count,
                    'percentage': choice.vote_percentage
                })

            return {
                'poll_id': poll.id,
                'total_votes': poll.total_votes,
                'total_participants': poll.total_participants,
                'choices': choices_stats
            }

        except Poll.DoesNotExist:
            return None