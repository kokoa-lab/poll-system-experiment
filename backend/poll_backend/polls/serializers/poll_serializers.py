from rest_framework import serializers
from ..models import Poll, Choice
from .user_serializers import UserSerializer
from .choice_serializers import ChoiceSerializer, ChoiceCreateSerializer


class PollListSerializer(serializers.ModelSerializer):
    """투표 목록용 시리얼라이저 (간소화된 정보)"""
    created_by = UserSerializer(read_only=True)
    total_votes = serializers.ReadOnlyField()
    total_participants = serializers.ReadOnlyField()

    class Meta:
        model = Poll
        fields = [
            'id', 'title', 'description', 'poll_type',
            'start_date', 'end_date', 'is_active',
            'total_votes', 'total_participants', 'created_by',
            'created_at', 'show_real_time_results'
        ]


class PollDetailSerializer(serializers.ModelSerializer):
    """투표 상세용 시리얼라이저 (전체 정보)"""
    choices = ChoiceSerializer(many=True, read_only=True)
    created_by = UserSerializer(read_only=True)
    total_votes = serializers.ReadOnlyField()
    total_participants = serializers.ReadOnlyField()

    class Meta:
        model = Poll
        fields = [
            'id', 'title', 'description', 'poll_type',
            'max_votes_per_user', 'allow_multiple_same_choice',
            'show_real_time_results', 'show_vote_counts',
            'start_date', 'end_date', 'is_active',
            'choices', 'total_votes', 'total_participants',
            'created_by', 'created_at', 'updated_at'
        ]


class PollCreateSerializer(serializers.ModelSerializer):
    """투표 생성용 시리얼라이저"""
    choices = ChoiceCreateSerializer(many=True, write_only=True)

    class Meta:
        model = Poll
        fields = [
            'id', 'title', 'description', 'poll_type',
            'max_votes_per_user', 'allow_multiple_same_choice',
            'show_real_time_results', 'show_vote_counts',
            'start_date', 'end_date', 'choices'
        ]
        read_only_fields = ['id']

    def validate(self, data):
        """투표 생성 시 유효성 검사"""
        if data['start_date'] >= data['end_date']:
            raise serializers.ValidationError(
                "투표 시작일은 종료일보다 앞서야 합니다."
            )

        choices = data.get('choices', [])
        if not choices:
            raise serializers.ValidationError(
                "최소 하나의 선택지가 필요합니다."
            )

        # 찬반투표의 경우 정확히 2개의 선택지만 허용
        if data['poll_type'] == 'yes_no' and len(choices) != 2:
            raise serializers.ValidationError(
                "찬반투표는 정확히 2개의 선택지가 필요합니다."
            )

        # 선택지 텍스트 중복 검사
        choice_texts = [choice['text'] for choice in choices]
        if len(choice_texts) != len(set(choice_texts)):
            raise serializers.ValidationError(
                "중복된 선택지가 있습니다."
            )

        return data

    def create(self, validated_data):
        choices_data = validated_data.pop('choices')
        poll = Poll.objects.create(**validated_data)

        # 선택지 생성
        for choice_data in choices_data:
            Choice.objects.create(poll=poll, **choice_data)

        return poll