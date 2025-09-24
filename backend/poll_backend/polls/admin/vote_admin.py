from django.contrib import admin
from ..models import Vote


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = [
        'user',
        'poll',
        'choice',
        'voted_at',
        'ip_address'
    ]
    list_filter = [
        'poll',
        'choice',
        'voted_at'
    ]
    search_fields = [
        'user__username',
        'poll__title',
        'choice__text'
    ]
    readonly_fields = ['voted_at']
    date_hierarchy = 'voted_at'

    def has_add_permission(self, request):
        # 관리자에서 직접 투표를 추가하는 것을 방지
        return False