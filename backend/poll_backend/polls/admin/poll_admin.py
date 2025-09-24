from django.contrib import admin
from ..models import Poll
from .choice_admin import ChoiceInline


@admin.register(Poll)
class PollAdmin(admin.ModelAdmin):
    list_display = [
        'title',
        'poll_type',
        'total_votes_display',
        'total_participants_display',
        'is_active',
        'start_date',
        'end_date',
        'created_by'
    ]
    list_filter = [
        'poll_type',
        'is_active',
        'created_at',
        'start_date',
        'end_date'
    ]
    search_fields = ['title', 'description']
    readonly_fields = [
        'created_at',
        'updated_at',
        'total_votes_display',
        'total_participants_display'
    ]

    fieldsets = (
        ('기본 정보', {
            'fields': ('title', 'description', 'poll_type', 'created_by')
        }),
        ('투표 설정', {
            'fields': (
                'max_votes_per_user',
                'allow_multiple_same_choice',
                'show_real_time_results',
                'show_vote_counts'
            )
        }),
        ('투표 기간', {
            'fields': ('start_date', 'end_date')
        }),
        ('상태', {
            'fields': ('is_active',)
        }),
        ('통계', {
            'fields': ('total_votes_display', 'total_participants_display'),
            'classes': ('collapse',)
        }),
        ('메타 정보', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    inlines = [ChoiceInline]

    def total_votes_display(self, obj):
        return obj.total_votes
    total_votes_display.short_description = '총 투표 수'

    def total_participants_display(self, obj):
        return obj.total_participants
    total_participants_display.short_description = '총 참여자 수'

    def save_model(self, request, obj, form, change):
        if not change:  # 새로 생성하는 경우
            obj.created_by = request.user
        super().save_model(request, obj, form, change)