from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import json

from .models import Poll, Vote
from .serializers import PollListSerializer


@receiver(post_save, sender=Poll)
def poll_created_or_updated(sender, instance, created, **kwargs):
    """투표 생성 또는 업데이트 시그널"""
    channel_layer = get_channel_layer()

    if channel_layer:
        serializer = PollListSerializer(instance)
        poll_data = serializer.data

        if created:
            # 새 투표 생성 시 투표 목록 그룹에 알림
            async_to_sync(channel_layer.group_send)(
                'poll_list',
                {
                    'type': 'poll_created',
                    'poll_data': poll_data
                }
            )
        else:
            # 투표 업데이트 시
            async_to_sync(channel_layer.group_send)(
                'poll_list',
                {
                    'type': 'poll_updated',
                    'poll_data': poll_data
                }
            )

            # 개별 투표 그룹에도 알림
            async_to_sync(channel_layer.group_send)(
                f'poll_{instance.id}',
                {
                    'type': 'poll_update',
                    'data': {
                        'type': 'poll_updated',
                        'poll': poll_data
                    }
                }
            )


@receiver(post_save, sender=Vote)
def vote_cast(sender, instance, created, **kwargs):
    """투표 참여 시그널"""
    if not created:
        return

    channel_layer = get_channel_layer()

    if channel_layer:
        poll = instance.poll
        choice = instance.choice

        # 개별 투표 그룹에 투표 참여 알림
        async_to_sync(channel_layer.group_send)(
            f'poll_{poll.id}',
            {
                'type': 'vote_cast',
                'poll_id': poll.id,
                'choice_id': choice.id,
                'new_count': choice.vote_count,
                'total_votes': poll.total_votes,
                'total_participants': poll.total_participants
            }
        )

        # 투표 목록 그룹에 통계 업데이트 알림
        async_to_sync(channel_layer.group_send)(
            'poll_list',
            {
                'type': 'poll_stats_update',
                'poll_id': poll.id,
                'stats': {
                    'total_votes': poll.total_votes,
                    'total_participants': poll.total_participants
                }
            }
        )