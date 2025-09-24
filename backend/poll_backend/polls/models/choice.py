from django.db import models
from .poll import Poll


class Choice(models.Model):
    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name='choices',
        verbose_name='투표'
    )
    text = models.CharField(max_length=200, verbose_name='선택지 내용')
    order = models.PositiveIntegerField(default=0, verbose_name='정렬 순서')

    class Meta:
        verbose_name = '선택지'
        verbose_name_plural = '선택지 목록'
        ordering = ['order', 'id']
        unique_together = ['poll', 'text']

    def __str__(self):
        return f"{self.poll.title} - {self.text}"

    @property
    def vote_count(self):
        return self.votes.count()

    @property
    def vote_percentage(self):
        total_votes = self.poll.total_votes
        if total_votes == 0:
            return 0
        return round((self.vote_count / total_votes) * 100, 2)