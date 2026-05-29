# import os

# from django.core.asgi import get_asgi_application

# os.environ.setdefault("DJANGO_SETTINGS_MODULE", "src.settings")

# application = get_asgi_application()


# import os
# import sys

# # Make project root available for imports
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# # Set Django settings
# os.environ.setdefault("DJANGO_SETTINGS_MODULE", "src.settings")

# from django.core.asgi import get_asgi_application
# from starlette.routing import Router, Route, Mount
# from fast_raw import fast_raw_view  # import after settings configured

# django_app = get_asgi_application()

# # Router with fast endpoint and normal Django endpoints
# application = Router(
#     routes=[
#         Route("/fast/", fast_raw_view),
#         Mount("/", app=django_app),
#     ]
# )


import os
import django
from channels.routing import get_default_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "src.settings")
django.setup()
application = get_default_application()
