from celery import shared_task
from ..models import VoteSession


@shared_task
def cleanup_expired_vote_sessions():
    """만료된 투표 세션 정리 태스크"""
    from django.utils import timezone
    from datetime import timedelta

    # 30분 이상 완료되지 않은 세션 삭제
    expiry_time = timezone.now() - timedelta(minutes=30)

    expired_sessions = VoteSession.objects.filter(
        created_at__lt=expiry_time,
        is_completed=False
    )

    count = expired_sessions.count()
    expired_sessions.delete()

    return f'정리된 만료 세션 수: {count}'