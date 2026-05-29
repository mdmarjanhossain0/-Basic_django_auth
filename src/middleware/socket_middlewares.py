from django.contrib.auth.models import AnonymousUser
from rest_framework.authtoken.models import Token
from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware


from rest_framework_simplejwt.tokens import UntypedToken
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
# from django.contrib.auth.models import 

from apps.account.models import Account


@database_sync_to_async
def get_user_from_token(token):
    try:
        # Decode the JWT
        decoded_data = UntypedToken(token)
        user_id = decoded_data.get('user_id')
        user = Account.objects.get(pk=int(user_id))
        return user

    except BaseException as e:
        print("get user from token exception")
        print(e)
        return None

# taken from https://gist.github.com/AliRn76/1fb99688315bedb2bf32fc4af0e50157
class DjangoTokenAuthMiddleware(BaseMiddleware):
    def __init__(self, inner):
        super().__init__(inner)

    async def __call__(self, scope, receive, send):
        user = None
        try:
            token_key = (dict((x.split('=') for x in scope['query_string'].decode().split("&")))).get('token', None)
            user = await get_user_from_token(token_key)
            scope['user'] = user
        except:
            token_key = None
        
        if not user:
            try:
                mobile = (dict((x.split('=') for x in scope['query_string'].decode().split("&")))).get('mobile', None)
                scope['mobile'] = mobile
                name = (dict((x.split('=') for x in scope['query_string'].decode().split("&")))).get('name', None)
                scope['name'] = name
            except:
                scope["mobile"] = None
                scope["name"] = None
        return await super().__call__(scope, receive, send)