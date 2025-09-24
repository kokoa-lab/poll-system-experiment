from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from celery.result import AsyncResult
from django.utils import timezone
from ..models import Poll, Vote
from ..serializers import VoteCreateSerializer
from ..tasks import process_vote
from .utils import get_client_ip


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def vote_on_poll(request, poll_id):
    """투표 참여 API"""
    try:
        poll = Poll.objects.get(id=poll_id, is_active=True)
    except Poll.DoesNotExist:
        return Response(
            {'error': '투표를 찾을 수 없습니다.'},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = VoteCreateSerializer(
        data=request.data,
        context={'request': request}
    )

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    choice = serializer.validated_data['choice']

    # IP 주소 획득
    ip_address = get_client_ip(request)

    # Celery 태스크로 비동기 처리
    task = process_vote.delay(
        poll_id=poll.id,
        choice_id=choice.id,
        user_id=request.user.id,
        ip_address=ip_address
    )

    return Response({
        'task_id': task.id,
        'message': '투표가 처리 중입니다. 잠시 후 결과를 확인해주세요.'
    }, status=status.HTTP_202_ACCEPTED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def check_vote_result(request, task_id):
    """투표 처리 결과 확인 API"""
    result = AsyncResult(task_id)

    if result.ready():
        return Response({
            'status': 'completed',
            'result': result.result
        })
    else:
        return Response({
            'status': 'pending',
            'message': '투표 처리 중입니다.'
        })


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def cancel_vote(request, vote_id):
    """투표 ID로 투표 취소 API"""
    try:
        vote = Vote.objects.get(id=vote_id, user=request.user)
    except Vote.DoesNotExist:
        return Response(
            {'error': '취소할 투표가 없습니다.'},
            status=status.HTTP_404_NOT_FOUND
        )

    poll = vote.poll

    # 투표 기간 검사 (진행 중인 투표만 취소 가능)
    now = timezone.now()

    if now < poll.start_date:
        return Response(
            {'error': '아직 투표 시작 시간이 아닙니다.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if now > poll.end_date:
        return Response(
            {'error': '투표가 종료되어 취소할 수 없습니다.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not poll.is_active:
        return Response(
            {'error': '비활성화된 투표입니다.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # 투표 삭제
    vote.delete()

    return Response({
        'success': True,
        'message': '투표가 취소되었습니다.'
    }, status=status.HTTP_200_OK)