"""
自定义Django模板过滤器
"""
import os
from django import template

register = template.Library()

@register.filter
def basename(value):
    """获取文件名（不含路径）"""
    if value:
        return os.path.basename(value)
    return ''
