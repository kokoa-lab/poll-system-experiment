from rest_framework import generics, permissions
from django.utils import timezone
from ..models import Poll
from ..serializers import PollListSerializer, PollDetailSerializer, PollCreateSerializer


class PollListCreateView(generics.ListCreateAPIView):
    """투표 목록 조회 및 생성"""
    queryset = Poll.objects.filter(is_active=True)
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PollCreateSerializer
        return PollListSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    def get_queryset(self):
        queryset = super().get_queryset()

        # 필터링 옵션
        poll_type = self.request.query_params.get('type')
        if poll_type:
            queryset = queryset.filter(poll_type=poll_type)

        # 진행 중인 투표만 조회
        is_active_only = self.request.query_params.get('active_only')
        if is_active_only == 'true':
            now = timezone.now()
            queryset = queryset.filter(
                start_date__lte=now,
                end_date__gte=now
            )

        return queryset.order_by('-created_at')


class PollDetailView(generics.RetrieveUpdateDestroyAPIView):
    """투표 상세 조회, 수정, 삭제"""
    queryset = Poll.objects.filter(is_active=True)
    serializer_class = PollDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_permissions(self):
        """조회는 모든 인증된 사용자, 수정/삭제는 생성자만"""
        if self.request.method == 'GET':
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]

    def get_object(self):
        obj = super().get_object()
        # 수정/삭제 권한 검사
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            if obj.created_by != self.request.user and not self.request.user.is_staff:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("투표 생성자만 수정/삭제할 수 있습니다.")
        return obj