"""
视频应用 - URL路由（简化版）
"""
from django.urls import path
from . import views

urlpatterns = [
    # 页面
    path('', views.index, name='index'),
    path('task/<str:task_id>/', views.task_detail, name='task_detail'),
    path('tasks/', views.task_list, name='task_list'),
    
    # API
    path('create_task/', views.create_task, name='create_task'),
    path('status/<str:task_id>/', views.task_status, name='task_status'),
]
