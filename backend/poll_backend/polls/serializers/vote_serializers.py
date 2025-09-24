from rest_framework import serializers
from ..models import Vote
from .user_serializers import UserSerializer
from .choice_serializers import ChoiceSerializer


class VoteCreateSerializer(serializers.ModelSerializer):
    """투표 참여용 시리얼라이저"""
    class Meta:
        model = Vote
        fields = ['choice']

    def validate(self, data):
        """투표 유효성 검사"""
        choice = data['choice']
        poll = choice.poll
        user = self.context['request'].user

        # 투표 활성 상태 검사
        if not poll.is_active:
            raise serializers.ValidationError("비활성화된 투표입니다.")

        # 투표 기간 검사
        from django.utils import timezone
        now = timezone.now()

        if now < poll.start_date:
            raise serializers.ValidationError("아직 투표 시작 시간이 아닙니다.")

        if now > poll.end_date:
            raise serializers.ValidationError("투표가 종료되었습니다.")

        return data


class VoteSerializer(serializers.ModelSerializer):
    """투표 기록 조회용 시리얼라이저"""
    choice = ChoiceSerializer(read_only=True)
    user = UserSerializer(read_only=True)
    poll_title = serializers.CharField(source='poll.title', read_only=True)

    class Meta:
        model = Vote
        fields = [
            'id', 'poll_title', 'choice', 'user',
            'voted_at', 'ip_address'
        ]
        read_only_fields = ['id', 'voted_at', 'ip_address']