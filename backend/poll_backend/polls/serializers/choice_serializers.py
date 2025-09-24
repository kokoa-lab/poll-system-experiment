from rest_framework import serializers
from ..models import Choice


class ChoiceSerializer(serializers.ModelSerializer):
    vote_count = serializers.ReadOnlyField()
    vote_percentage = serializers.ReadOnlyField()

    class Meta:
        model = Choice
        fields = ['id', 'text', 'order', 'vote_count', 'vote_percentage']
        read_only_fields = ['id', 'vote_count', 'vote_percentage']


class ChoiceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ['text', 'order']