"""
视频生成应用 - 数据模型
"""
from django.db import models
from django.utils import timezone


class VideoTask(models.Model):
    """视频生成任务模型"""
    
    STATUS_CHOICES = [
        ('pending', '等待中'),
        ('running', '生成中'),
        ('success', '成功'),
        ('failed', '失败'),
    ]
    
    # 任务信息
    task_id = models.CharField('任务ID', max_length=100, unique=True, db_index=True)
    keyword = models.CharField('关键词', max_length=200)
    model_name = models.CharField('LLM模型', max_length=100)
    status = models.CharField('状态', max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # 配置参数
    tts_speed = models.FloatField('语速', default=1.0)
    tts_voice = models.CharField('音色', max_length=20, default='female')
    
    # 生成内容
    topic_title = models.CharField('热点标题', max_length=500, blank=True)
    topic_source = models.CharField('来源', max_length=200, blank=True)
    topic_content = models.TextField('热点内容', blank=True)
    
    script_text = models.TextField('生成的脚本', blank=True)
    duration = models.FloatField('视频时长(秒)', null=True, blank=True)
    
    # 输出文件路径（相对路径）
    video_path = models.CharField('视频文件', max_length=500, blank=True)
    audio_path = models.CharField('音频文件', max_length=500, blank=True)
    subtitle_path = models.CharField('字幕文件', max_length=500, blank=True)
    
    # 错误信息
    error_message = models.TextField('错误信息', blank=True)
    logs = models.TextField('执行日志', blank=True)
    
    # 时间戳
    created_at = models.DateTimeField('创建时间', default=timezone.now)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    completed_at = models.DateTimeField('完成时间', null=True, blank=True)
    
    class Meta:
        db_table = 'video_tasks'
        verbose_name = '视频任务'
        verbose_name_plural = '视频任务'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.keyword} - {self.get_status_display()}"
    
    def get_execution_time(self):
        """获取执行时间"""
        if self.completed_at:
            delta = self.completed_at - self.created_at
            return delta.total_seconds()
        return None
