from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from ..serializers import UserRegistrationSerializer, UserSerializer


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register_user(request):
    """사용자 회원가입 API"""
    serializer = UserRegistrationSerializer(data=request.data)

    if serializer.is_valid():
        user = serializer.save()

        # 회원가입 성공 시 사용자 정보 반환
        user_serializer = UserSerializer(user)

        return Response({
            'success': True,
            'message': '회원가입이 완료되었습니다.',
            'user': user_serializer.data
        }, status=status.HTTP_201_CREATED)

    return Response({
        'success': False,
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_profile(request):
    """사용자 프로필 조회 API"""
    serializer = UserSerializer(request.user)
    return Response(serializer.data)