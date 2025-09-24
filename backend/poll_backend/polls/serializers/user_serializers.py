from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm', 'first_name', 'last_name']
        extra_kwargs = {
            'password': {'write_only': True},
            'email': {'required': True}
        }

    def validate(self, attrs):
        """비밀번호 확인 및 기타 유효성 검사"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError(
                {"password_confirm": "비밀번호가 일치하지 않습니다."}
            )

        # 사용자명 중복 검사
        if User.objects.filter(username=attrs['username']).exists():
            raise serializers.ValidationError(
                {"username": "이미 사용 중인 사용자명입니다."}
            )

        # 이메일 중복 검사
        if User.objects.filter(email=attrs['email']).exists():
            raise serializers.ValidationError(
                {"email": "이미 사용 중인 이메일입니다."}
            )

        return attrs

    def create(self, validated_data):
        """사용자 생성"""
        # password_confirm 제거
        validated_data.pop('password_confirm', None)

        # 사용자 생성
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        return user