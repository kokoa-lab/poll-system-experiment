from django.urls import path
from . import views

app_name = 'polls'

urlpatterns = [
    # 투표 CRUD
    path('', views.PollListCreateView.as_view(), name='poll-list-create'),
    path('<int:pk>/', views.PollDetailView.as_view(), name='poll-detail'),

    # 투표 참여
    path('<int:poll_id>/vote/', views.vote_on_poll, name='vote-on-poll'),
    path('vote/<int:vote_id>/cancel/', views.cancel_vote, name='cancel-vote'),
    path('vote-result/<str:task_id>/', views.check_vote_result, name='check-vote-result'),

    # 통계 및 상태
    path('<int:poll_id>/statistics/', views.poll_statistics, name='poll-statistics'),
    path('<int:poll_id>/user-status/', views.user_poll_status, name='user-poll-status'),

    # 사용자 투표 기록
    path('user/history/', views.user_vote_history, name='user-vote-history'),

    # 사용자 관리
    path('auth/register/', views.register_user, name='register-user'),
    path('user/profile/', views.user_profile, name='user-profile'),
]