from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class Poll(models.Model):
    POLL_TYPE_CHOICES = [
        ('yes_no', '찬반투표'),
        ('multiple_choice', '객관식투표'),
    ]

    title = models.CharField(max_length=200, verbose_name='투표 제목')
    description = models.TextField(blank=True, verbose_name='투표 설명')
    poll_type = models.CharField(
        max_length=20,
        choices=POLL_TYPE_CHOICES,
        verbose_name='투표 유형'
    )

    # 투표 참여 제한 설정
    max_votes_per_user = models.PositiveIntegerField(
        default=1,
        verbose_name='사용자당 최대 투표 횟수'
    )
    allow_multiple_same_choice = models.BooleanField(
        default=False,
        verbose_name='같은 보기 중복 선택 허용'
    )

    # 결과 공개 설정
    show_real_time_results = models.BooleanField(
        default=True,
        verbose_name='실시간 결과 공개'
    )
    show_vote_counts = models.BooleanField(
        default=True,
        verbose_name='투표 수 공개'
    )

    # 투표 기간
    start_date = models.DateTimeField(verbose_name='투표 시작일')
    end_date = models.DateTimeField(verbose_name='투표 종료일')

    # 메타 정보
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='생성자'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='생성일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')
    is_active = models.BooleanField(default=True, verbose_name='활성 상태')

    class Meta:
        verbose_name = '투표'
        verbose_name_plural = '투표 목록'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def clean(self):
        if self.start_date and self.end_date:
            if self.start_date >= self.end_date:
                raise ValidationError('투표 시작일은 종료일보다 앞서야 합니다.')

    @property
    def total_votes(self):
        return self.votes.count()

    @property
    def total_participants(self):
        return self.votes.values('user').distinct().count()