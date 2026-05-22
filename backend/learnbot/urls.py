from django.urls import path, include, re_path
from django.http import HttpResponse
from django.conf import settings
import os


def serve_app(request, path=None):
    html_path = os.path.join(settings.BASE_DIR, 'templates', 'index.html')
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()
    return HttpResponse(content, content_type='text/html')


urlpatterns = [
    path('api/', include('bot.urls')),
    re_path(r'^(?!api/|static/).*$', serve_app),
]
