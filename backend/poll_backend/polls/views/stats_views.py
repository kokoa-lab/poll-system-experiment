from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Count, Max
import json
import redis
from ..models import Poll, Vote
from ..tasks import generate_poll_statistics


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def poll_statistics(request, poll_id):
    """투표 통계 조회 API"""
    try:
        poll = Poll.objects.get(id=poll_id)
    except Poll.DoesNotExist:
        return Response(
            {'error': '투표를 찾을 수 없습니다.'},
            status=status.HTTP_404_NOT_FOUND
        )

    # Redis에서 캐시된 통계 조회
    redis_client = redis.Redis.from_url('redis://redis:6379/0')
    stats_key = f"poll_stats:{poll_id}"
    cached_stats = redis_client.get(stats_key)

    if cached_stats:
        stats_data = json.loads(cached_stats)
        return Response(stats_data)

    # 캐시가 없으면 새로 생성
    task = generate_poll_statistics.delay(poll_id)
    result = task.get(timeout=10)  # 10초 대기

    if 'error' in result:
        return Response(result, status=status.HTTP_400_BAD_REQUEST)

    return Response(result)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_vote_history(request):
    """사용자 투표 기록 조회 API"""
    user = request.user

    # 사용자가 참여한 투표들
    user_votes = Vote.objects.filter(user=user).values(
        'poll_id', 'poll__title'
    ).annotate(
        vote_count=Count('id'),
        last_voted_at=Max('voted_at')
    ).order_by('-last_voted_at')

    result = []
    for vote_data in user_votes:
        poll_id = vote_data['poll_id']

        # 해당 투표에서 사용자가 선택한 항목들
        user_choices = Vote.objects.filter(
            poll_id=poll_id,
            user=user
        ).select_related('choice').values(
            'id',
            'choice__id',
            'choice__text',
            'voted_at'
        )

        result.append({
            'poll_id': poll_id,
            'poll_title': vote_data['poll__title'],
            'choices': list(user_choices),
            'vote_count': vote_data['vote_count'],
            'last_voted_at': vote_data['last_voted_at']
        })

    return Response(result)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_poll_status(request, poll_id):
    """특정 투표에 대한 사용자 상태 조회"""
    try:
        poll = Poll.objects.get(id=poll_id, is_active=True)
    except Poll.DoesNotExist:
        return Response(
            {'error': '투표를 찾을 수 없습니다.'},
            status=status.HTTP_404_NOT_FOUND
        )

    user = request.user
    user_votes = Vote.objects.filter(poll=poll, user=user)

    voted_choices = [
        {
            'vote_id': vote.id,
            'choice_id': vote.choice.id,
            'choice_text': vote.choice.text,
            'voted_at': vote.voted_at
        }
        for vote in user_votes
    ]

    remaining_votes = max(0, poll.max_votes_per_user - user_votes.count())

    return Response({
        'poll_id': poll.id,
        'user_id': user.id,
        'voted_choices': voted_choices,
        'vote_count': user_votes.count(),
        'max_votes_per_user': poll.max_votes_per_user,
        'remaining_votes': remaining_votes,
        'can_vote': remaining_votes > 0
    })