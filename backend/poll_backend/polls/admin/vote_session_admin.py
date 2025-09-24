from django.contrib import admin
from ..models import VoteSession


@admin.register(VoteSession)
class VoteSessionAdmin(admin.ModelAdmin):
    list_display = [
        'poll',
        'user',
        'session_key',
        'is_completed',
        'created_at'
    ]
    list_filter = [
        'is_completed',
        'created_at',
        'poll'
    ]
    search_fields = [
        'user__username',
        'poll__title',
        'session_key'
    ]
    readonly_fields = ['created_at']

    def has_add_permission(self, request):
        # 관리자에서 직접 세션을 추가하는 것을 방지
        return False