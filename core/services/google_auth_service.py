from django.conf import settings
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from apps.account.models import (
    Account
)






def google_auth(token):
    try:
        id_info = id_token.verify_oauth2_token(
            token, 
            google_requests.Request(), 
            settings.GOOGLE_OAUTH_CLIENT_ID
        )

        email = id_info['email']
        first_name = id_info.get('given_name', '')
        last_name = id_info.get('family_name', '')
        profile_pic_url = id_info.get('picture', '')

        user, created = Account.objects.get_or_create(email=email)
        if created:
            user.set_unusable_password()
            user.username = first_name + ' ' + last_name
            user.registration_method = 'google'
            user.tenant_id = 1
            user.save()
        return user
    except:
        return None