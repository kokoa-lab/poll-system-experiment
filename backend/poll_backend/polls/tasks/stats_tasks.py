from celery import shared_task
import redis
import json
from ..models import Poll, Vote


@shared_task
def generate_poll_statistics(poll_id):
    """투표 통계 생성 태스크"""
    try:
        poll = Poll.objects.get(id=poll_id)

        # 기본 통계
        total_votes = poll.total_votes
        total_participants = poll.total_participants

        # 선택지별 통계
        choices_stats = []
        for choice in poll.choices.all():
            choices_stats.append({
                'choice_id': choice.id,
                'choice_text': choice.text,
                'vote_count': choice.vote_count,
                'percentage': choice.vote_percentage
            })

        # 시간대별 투표 분포 (최근 24시간)
        from django.utils import timezone
        from datetime import timedelta

        last_24h = timezone.now() - timedelta(hours=24)
        recent_votes = Vote.objects.filter(
            poll=poll,
            voted_at__gte=last_24h
        ).values('voted_at')

        # Redis에 통계 캐시
        redis_client = redis.Redis.from_url('redis://redis:6379/0')
        stats_key = f"poll_stats:{poll_id}"

        stats_data = {
            'poll_id': poll_id,
            'total_votes': total_votes,
            'total_participants': total_participants,
            'choices': choices_stats,
            'updated_at': timezone.now().isoformat()
        }

        redis_client.setex(
            stats_key,
            timedelta(minutes=5),  # 5분 캐시
            json.dumps(stats_data, ensure_ascii=False)
        )

        return stats_data

    except Poll.DoesNotExist:
        return {'error': '투표를 찾을 수 없습니다.'}