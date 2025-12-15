#!/usr/bin/env python
"""
快速测试脚本 - 验证系统是否正常工作
"""
import sys
import os

def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("❌ Python版本过低，需要3.9+")
        return False
    print(f"✅ Python版本: {version.major}.{version.minor}.{version.micro}")
    return True

def check_dependencies():
    """检查依赖包"""
    packages = ['django', 'google.genai', 'edge_tts', 'requests']
    all_ok = True
    
    for pkg in packages:
        try:
            if pkg == 'google.genai':
                __import__('google.genai')
            else:
                __import__(pkg)
            print(f"✅ {pkg} 已安装")
        except ImportError:
            print(f"❌ {pkg} 未安装")
            all_ok = False
    
    return all_ok

def check_ffmpeg():
    """检查FFmpeg"""
    try:
        import subprocess
        result = subprocess.run(['ffmpeg', '-version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            version = result.stdout.split('\n')[0]
            print(f"✅ FFmpeg: {version}")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ FFmpeg 未安装")
    return False

def check_api_key():
    """检查API密钥"""
    api_key = os.getenv('GOOGLE_API_KEY')
    if api_key:
        print(f"✅ GOOGLE_API_KEY 已设置 ({api_key[:10]}...)")
        return True
    else:
        print("⚠️  GOOGLE_API_KEY 未设置（使用Ollama时不需要）")
        return None

def check_ollama():
    """检查Ollama服务"""
    try:
        import requests
        resp = requests.get('http://localhost:11434/api/tags', timeout=2)
        if resp.status_code == 200:
            models = resp.json().get('models', [])
            print(f"✅ Ollama服务运行中，已安装 {len(models)} 个模型")
            return True
    except:
        pass
    
    print("⚠️  Ollama服务未启动（使用Gemini时不需要）")
    return None

def check_database():
    """检查数据库"""
    if os.path.exists('db.sqlite3'):
        print("✅ 数据库文件存在")
        return True
    else:
        print("⚠️  数据库文件不存在，需要运行 python manage.py migrate")
        return None

def main():
    print("=" * 50)
    print("🔍 系统环境检查")
    print("=" * 50)
    print()
    
    results = []
    
    # 必需检查
    print("【必需项】")
    results.append(("Python版本", check_python_version()))
    results.append(("依赖包", check_dependencies()))
    results.append(("FFmpeg", check_ffmpeg()))
    
    print()
    print("【可选项】")
    results.append(("API密钥", check_api_key()))
    results.append(("Ollama服务", check_ollama()))
    results.append(("数据库", check_database()))
    
    print()
    print("=" * 50)
    
    # 统计结果
    required_ok = all(r[1] for r in results[:3])
    optional_ok = any(r[1] for r in results[3:5])
    
    if required_ok and optional_ok:
        print("✅ 系统环境正常，可以开始使用！")
        print()
        print("快速开始:")
        print("  1. 命令行: python ad_pipeline.py -t '主题' -p gemini")
        print("  2. Web界面: python manage.py runserver")
        return 0
    else:
        print("❌ 系统环境存在问题，请根据上述提示修复")
        print()
        if not required_ok:
            print("缺少必需项，请安装:")
            print("  pip install -r requirements.txt")
        if not optional_ok:
            print("至少需要配置以下之一:")
            print("  - GOOGLE_API_KEY环境变量（使用Gemini）")
            print("  - Ollama服务（使用本地模型）")
        return 1

if __name__ == '__main__':
    sys.exit(main())
