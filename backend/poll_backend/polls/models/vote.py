from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .poll import Poll
from .choice import Choice


class Vote(models.Model):
    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name='votes',
        verbose_name='투표'
    )
    choice = models.ForeignKey(
        Choice,
        on_delete=models.CASCADE,
        related_name='votes',
        verbose_name='선택지'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='투표자'
    )
    voted_at = models.DateTimeField(auto_now_add=True, verbose_name='투표일시')

    # IP 주소 기록 (동시성 체크를 위한 추가 정보)
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        verbose_name='IP 주소'
    )

    class Meta:
        verbose_name = '투표 기록'
        verbose_name_plural = '투표 기록 목록'
        ordering = ['-voted_at']
        indexes = [
            models.Index(fields=['poll', 'user']),
            models.Index(fields=['poll', 'choice']),
            models.Index(fields=['voted_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.poll.title} - {self.choice.text}"

    def clean(self):
        # 투표 유효성 검사
        if self.choice.poll != self.poll:
            raise ValidationError('선택지가 해당 투표에 속하지 않습니다.')

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)