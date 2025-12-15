"""
ASGI配置（用于异步支持）
"""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'video_project.settings')
application = get_asgi_application()
