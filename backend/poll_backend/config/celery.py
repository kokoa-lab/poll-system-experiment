import os
from celery import Celery
from django.conf import settings

# Django 설정 모듈 지정
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('poll_server')

# Django 설정을 사용하여 Celery 구성
app.config_from_object('django.conf:settings', namespace='CELERY')

# Django 앱에서 태스크 자동 검색
app.autodiscover_tasks()

# 주기적 태스크 설정
app.conf.beat_schedule = {
    'cleanup-expired-sessions': {
        'task': 'polls.tasks.cleanup_expired_vote_sessions',
        'schedule': 300.0,  # 5분마다 실행
    },
}

app.conf.timezone = 'Asia/Seoul'

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')