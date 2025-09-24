from django.db import models
from django.contrib.auth.models import User
from .poll import Poll


class VoteSession(models.Model):
    """동시성 처리를 위한 투표 세션 모델"""
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    session_key = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_completed = models.BooleanField(default=False)

    class Meta:
        verbose_name = '투표 세션'
        verbose_name_plural = '투표 세션 목록'
        unique_together = ['poll', 'user', 'session_key']