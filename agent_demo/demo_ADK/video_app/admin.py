"""
Admin管理界面配置
"""
from django.contrib import admin
from .models import VideoTask


@admin.register(VideoTask)
class VideoTaskAdmin(admin.ModelAdmin):
    list_display = ['task_id', 'keyword', 'status', 'model_name', 'duration', 'created_at']
    list_filter = ['status', 'model_name', 'created_at']
    search_fields = ['task_id', 'keyword', 'topic_title']
    readonly_fields = ['task_id', 'created_at', 'updated_at', 'completed_at']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('task_id', 'keyword', 'model_name', 'status')
        }),
        ('配置参数', {
            'fields': ('tts_speed', 'tts_voice')
        }),
        ('生成内容', {
            'fields': ('topic_title', 'topic_source', 'topic_content', 'script_text', 'duration')
        }),
        ('输出文件', {
            'fields': ('video_path', 'audio_path', 'subtitle_path')
        }),
        ('错误信息', {
            'fields': ('error_message', 'logs')
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at', 'completed_at')
        }),
    )
