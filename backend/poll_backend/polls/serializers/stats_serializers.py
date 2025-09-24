from rest_framework import serializers


class PollStatsSerializer(serializers.Serializer):
    """투표 통계용 시리얼라이저"""
    poll_id = serializers.IntegerField()
    total_votes = serializers.IntegerField()
    total_participants = serializers.IntegerField()
    choices = serializers.ListField(
        child=serializers.DictField()
    )
    updated_at = serializers.DateTimeField()


class UserVoteHistorySerializer(serializers.Serializer):
    """사용자 투표 기록용 시리얼라이저"""
    poll_id = serializers.IntegerField()
    poll_title = serializers.CharField()
    choices = serializers.ListField(
        child=serializers.DictField()
    )
    vote_count = serializers.IntegerField()
    last_voted_at = serializers.DateTimeField()