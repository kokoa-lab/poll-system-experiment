from channels.middleware import BaseMiddleware
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from jwt import decode as jwt_decode
from django.conf import settings
from urllib.parse import parse_qs

User = get_user_model()


@database_sync_to_async
def get_user_by_id(user_id):
    try:
        return User.objects.get(id=user_id)
    except User.DoesNotExist:
        return AnonymousUser()


class JWTAuthMiddleware(BaseMiddleware):
    """
    WebSocket 연결을 위한 JWT 인증 미들웨어
    """

    def __init__(self, inner):
        self.inner = inner

    async def __call__(self, scope, receive, send):
        # WebSocket 연결이 아니면 그대로 통과
        if scope['type'] != 'websocket':
            return await self.inner(scope, receive, send)

        # 쿼리 파라미터에서 토큰 추출
        query_string = scope.get('query_string', b'')
        query_params = parse_qs(query_string.decode())
        token = query_params.get('token', [None])[0]

        if token:
            try:
                # JWT 토큰 검증
                UntypedToken(token)

                # 토큰에서 사용자 ID 추출
                decoded_data = jwt_decode(
                    token,
                    settings.SECRET_KEY,
                    algorithms=['HS256']
                )
                user_id = decoded_data.get('user_id')

                if user_id:
                    scope['user'] = await get_user_by_id(user_id)
                else:
                    scope['user'] = AnonymousUser()

            except (InvalidToken, TokenError, Exception):
                scope['user'] = AnonymousUser()
        else:
            scope['user'] = AnonymousUser()

        return await self.inner(scope, receive, send)