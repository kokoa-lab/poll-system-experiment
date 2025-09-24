from celery import shared_task
from django.contrib.auth.models import User
from django.db import transaction
from django.core.exceptions import ValidationError
import redis
import uuid
from ..models import Poll, Choice, Vote, VoteSession


@shared_task
def process_vote(poll_id, choice_id, user_id, ip_address=None):
    """
    투표 처리를 위한 Celery 태스크
    Redis 락을 이용하여 동시성 문제를 해결
    """
    redis_client = redis.Redis.from_url('redis://redis:6379/0')

    # 사용자별 투표 락 키
    lock_key = f"vote_lock:{poll_id}:{user_id}"
    session_key = str(uuid.uuid4())

    # 락 획득 시도 (최대 10초 대기)
    lock_acquired = False
    try:
        # 락 획득 (30초 타임아웃)
        lock_acquired = redis_client.set(lock_key, session_key, nx=True, ex=30)

        if not lock_acquired:
            return {
                'success': False,
                'error': '다른 투표가 처리 중입니다. 잠시 후 다시 시도해주세요.'
            }

        # 투표 처리
        result = _process_vote_with_validation(
            poll_id, choice_id, user_id, ip_address, session_key
        )

        return result

    except Exception as e:
        return {
            'success': False,
            'error': f'투표 처리 중 오류가 발생했습니다: {str(e)}'
        }
    finally:
        # 락 해제
        if lock_acquired:
            # Lua 스크립트를 사용하여 안전하게 락 해제
            lua_script = """
            if redis.call("get", KEYS[1]) == ARGV[1] then
                return redis.call("del", KEYS[1])
            else
                return 0
            end
            """
            redis_client.eval(lua_script, 1, lock_key, session_key)


def _process_vote_with_validation(poll_id, choice_id, user_id, ip_address, session_key):
    """투표 유효성 검사 및 처리"""
    try:
        with transaction.atomic():
            # 모델 조회
            poll = Poll.objects.select_for_update().get(id=poll_id, is_active=True)
            choice = Choice.objects.get(id=choice_id, poll=poll)
            user = User.objects.get(id=user_id)

            # 투표 세션 생성
            vote_session = VoteSession.objects.create(
                poll=poll,
                user=user,
                session_key=session_key
            )

            # 투표 유효성 검사
            validation_result = _validate_vote(poll, user, choice)
            if not validation_result['valid']:
                vote_session.delete()
                return {
                    'success': False,
                    'error': validation_result['error']
                }

            # 투표 생성
            vote = Vote.objects.create(
                poll=poll,
                choice=choice,
                user=user,
                ip_address=ip_address
            )

            # 투표 세션 완료 처리
            vote_session.is_completed = True
            vote_session.save()

            return {
                'success': True,
                'vote_id': vote.id,
                'message': '투표가 성공적으로 처리되었습니다.'
            }

    except Poll.DoesNotExist:
        return {
            'success': False,
            'error': '투표를 찾을 수 없거나 비활성 상태입니다.'
        }
    except Choice.DoesNotExist:
        return {
            'success': False,
            'error': '선택지를 찾을 수 없습니다.'
        }
    except User.DoesNotExist:
        return {
            'success': False,
            'error': '사용자를 찾을 수 없습니다.'
        }
    except Exception as e:
        return {
            'success': False,
            'error': f'투표 처리 중 오류가 발생했습니다: {str(e)}'
        }


def _validate_vote(poll, user, choice):
    """투표 유효성 검사"""

    # 1. 투표 기간 검사
    from django.utils import timezone
    now = timezone.now()

    if now < poll.start_date:
        return {
            'valid': False,
            'error': '아직 투표 시작 시간이 아닙니다.'
        }

    if now > poll.end_date:
        return {
            'valid': False,
            'error': '투표가 종료되었습니다.'
        }

    # 2. 사용자의 기존 투표 수 확인
    user_votes_count = Vote.objects.filter(poll=poll, user=user).count()

    if user_votes_count >= poll.max_votes_per_user:
        return {
            'valid': False,
            'error': f'최대 투표 횟수({poll.max_votes_per_user}회)를 초과했습니다.'
        }

    # 3. 같은 선택지 중복 투표 검사
    if not poll.allow_multiple_same_choice:
        existing_vote = Vote.objects.filter(
            poll=poll,
            user=user,
            choice=choice
        ).exists()

        if existing_vote:
            return {
                'valid': False,
                'error': '이미 해당 선택지에 투표했습니다.'
            }

    return {'valid': True}