from django.contrib import admin
from ..models import Choice


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 2
    fields = ['text', 'order']
    ordering = ['order']


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = [
        'text',
        'poll',
        'vote_count_display',
        'vote_percentage_display',
        'order'
    ]
    list_filter = ['poll']
    search_fields = ['text', 'poll__title']
    ordering = ['poll', 'order']

    def vote_count_display(self, obj):
        return obj.vote_count
    vote_count_display.short_description = '투표 수'

    def vote_percentage_display(self, obj):
        return f"{obj.vote_percentage}%"
    vote_percentage_display.short_description = '득표율'