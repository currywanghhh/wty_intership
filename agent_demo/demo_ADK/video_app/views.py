"""
广告视频生成应用 - 视图函数（简化版）
"""
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
import json
import uuid
import os
import sys
from pathlib import Path

# 添加项目路径
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from .models import VideoTask
from ad_pipeline import AdVideoPipeline


def index(request):
    """首页"""
    recent_tasks = VideoTask.objects.all().order_by('-created_at')[:10]
    
    stats = {
        'total': VideoTask.objects.count(),
        'success': VideoTask.objects.filter(status='success').count(),
        'failed': VideoTask.objects.filter(status='failed').count(),
        'running': VideoTask.objects.filter(status='running').count(),
    }
    
    return render(request, 'index.html', {
        'recent_tasks': recent_tasks,
        'stats': stats
    })


@csrf_exempt
@require_http_methods(["POST"])
def create_task(request):
    """创建并执行视频生成任务"""
    try:
        data = json.loads(request.body)
        theme = data.get('theme', '').strip()
        duration = int(data.get('duration', 30))
        provider = data.get('provider', 'gemini')
        model = data.get('model', None)
        
        if not theme:
            return JsonResponse({'error': '请输入广告主题'}, status=400)
        
        # 创建任务
        task_id = str(uuid.uuid4())
        task = VideoTask.objects.create(
            task_id=task_id,
            keyword=theme,
            model_name=f"{provider}/{model or 'default'}",
            status='running'
        )
        
        # 执行生成
        try:
            pipeline = AdVideoPipeline(provider=provider, model=model)
            result = pipeline.run(theme=theme, duration=duration)
            
            if result['status'] == 'success':
                task.status = 'success'
                task.duration = result.get('duration', duration)
                # 处理可能为None的视频路径
                if result.get('final_video'):
                    task.video_path = os.path.relpath(result['final_video'], BASE_DIR)
                task.script_text = result.get('script', '')
                task.completed_at = timezone.now()
            else:
                task.status = 'failed'
                task.error_message = result.get('message', '生成失败')
            
            task.save()
            
            return JsonResponse({
                'success': result['status'] == 'success',
                'task_id': task_id,
                'message': '视频生成成功' if task.status == 'success' else task.error_message,
                'details': {
                    'script': result.get('script', ''),
                    'has_video': bool(result.get('final_video')),
                    'duration': result.get('duration', duration)
                }
            })
            
        except Exception as e:
            task.status = 'failed'
            task.error_message = str(e)
            task.save()
            return JsonResponse({'error': str(e)}, status=500)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def task_detail(request, task_id):
    """任务详情"""
    task = get_object_or_404(VideoTask, task_id=task_id)
    
    # 构建视频URL
    video_url = None
    if task.status == 'success' and task.video_path:
        video_url = f'/media/{os.path.basename(task.video_path)}'
    
    return render(request, 'task_detail.html', {
        'task': task,
        'video_url': video_url
    })


def task_list(request):
    """任务列表"""
    status = request.GET.get('status', '')
    
    tasks = VideoTask.objects.all().order_by('-created_at')
    if status:
        tasks = tasks.filter(status=status)
    
    tasks = tasks[:50]
    
    return render(request, 'task_list.html', {
        'tasks': tasks,
        'current_status': status
    })


def task_status(request, task_id):
    """查询任务状态（API）"""
    try:
        task = get_object_or_404(VideoTask, task_id=task_id)
        
        data = {
            'task_id': task.task_id,
            'status': task.status,
            'theme': task.keyword,
            'created_at': task.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        }
        
        if task.status == 'success':
            data['video_url'] = f'/media/{os.path.basename(task.video_path)}'
            data['duration'] = task.duration
        elif task.status == 'failed':
            data['error'] = task.error_message
        
        return JsonResponse(data)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
