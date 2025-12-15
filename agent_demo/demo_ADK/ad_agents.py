"""
广告视频生成智能体系统 - 基于Google ADK框架
支持Ollama本地模型和在线API
"""
import os
from typing import Dict, Any
from google import genai
from google.genai import types


class LLMProvider:
    """统一的LLM提供者接口"""
    
    @staticmethod
    def get_client(provider: str = "gemini"):
        """获取LLM客户端"""
        if provider == "ollama":
            return OllamaClient()
        else:
            api_key = os.getenv('GOOGLE_API_KEY') or os.getenv('GEMINI_API_KEY')
            if not api_key:
                print("⚠️  未找到 GOOGLE_API_KEY，将使用 Ollama")
                return OllamaClient()
            return genai.Client(api_key=api_key)


class OllamaClient:
    """Ollama本地模型客户端"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        import requests
        self.base_url = base_url
        self.session = requests.Session()
    
    def generate_content(self, model: str, contents: str, **kwargs):
        """生成内容"""
        try:
            response = self.session.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": contents,
                    "stream": False
                },
                timeout=60
            )
            response.raise_for_status()
            
            data = response.json()
            if "response" not in data:
                raise ValueError(f"Ollama响应格式错误: {data}")
            
            class Response:
                def __init__(self, text):
                    self.text = text
            
            return Response(data["response"])
            
        except Exception as e:
            raise RuntimeError(f"Ollama调用失败: {str(e)}")


class ScriptWriterAgent:
    """智能体1: 广告脚本编写"""
    
    def __init__(self, provider: str = "gemini", model: str = None):
        self.name = "ScriptWriter"
        self.provider = provider
        self.model = model or ("gemini-2.0-flash-exp" if provider == "gemini" else "qwen3:8b")
        self.client = LLMProvider.get_client(provider)
        print(f"[{self.name}] 初始化完成 ({provider}/{self.model})")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行脚本生成"""
        print(f"\n[{self.name}] 开始生成脚本")
        
        theme = input_data.get('theme', '')
        duration = input_data.get('duration', 30)
        
        prompt = f"""创作一个{duration}秒的广告视频脚本。

主题：{theme}
时长：{duration}秒

要求：
1. 分为3-4个场景
2. 每个场景包含：scene_id、duration、scene_description、subtitle、voiceover

返回JSON：
{{
    "title": "标题",
    "total_duration": {duration},
    "scenes": [
        {{"scene_id": 1, "duration": 8, "scene_description": "描述", "subtitle": "字幕", "voiceover": "旁白"}}
    ]
}}"""
        
        try:
            if self.provider == "gemini":
                # Gemini API 调用
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )
                script_text = response.text.strip()
            else:
                # Ollama API 调用
                response = self.client.generate_content(
                    model=self.model,
                    contents=prompt
                )
                script_text = response.text.strip()
            
            # 提取JSON内容
            if '```json' in script_text:
                script_text = script_text.split('```json')[1].split('```')[0].strip()
            elif '```' in script_text:
                script_text = script_text.split('```')[1].split('```')[0].strip()
            
            import json
            script = json.loads(script_text)
            
            print(f"✓ 脚本生成成功: {script.get('title')}, {len(script.get('scenes', []))}个场景")
            
            return {'status': 'success', 'script': script}
            
        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            print(f"✗ 失败: {e}")
            print(f"详细错误:\n{error_detail}")
            return {'status': 'error', 'script': None, 'message': str(e)}


class StoryboardAgent:
    """智能体2: 分镜图生成"""
    
    def __init__(self, provider: str = "gemini"):
        self.name = "Storyboard"
        self.provider = provider
        if provider == "gemini":
            api_key = os.getenv('GEMINI_API_KEY')
            if api_key:
                self.client = genai.Client(api_key=api_key)
            else:
                self.client = None
        print(f"[{self.name}] 初始化完成")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行分镜图生成"""
        print(f"\n[{self.name}] 开始生成分镜图")
        
        script = input_data.get('script')
        output_dir = input_data.get('output_dir', 'output/storyboards')
        
        if not script:
            return {'status': 'error', 'storyboards': []}
        
        os.makedirs(output_dir, exist_ok=True)
        storyboards = []
        
        scenes = script.get('scenes', [])
        
        for scene in scenes:
            scene_id = scene['scene_id']
            description = scene['scene_description']
            
            print(f"  场景{scene_id}: {description[:50]}...")
            
            try:
                if self.provider == "gemini" and self.client:
                    response = self.client.models.generate_images(
                        model='imagen-3.0-generate-001',
                        prompt=f"Advertising storyboard: {description}",
                        number_of_images=1,
                        aspect_ratio='16:9'
                    )
                    
                    image_path = os.path.join(output_dir, f'scene_{scene_id}.png')
                    
                    if response.images:
                        with open(image_path, 'wb') as f:
                            f.write(response.images[0]._image_bytes)
                        
                        print(f"  ✓ 已保存")
                        storyboards.append({'scene_id': scene_id, 'image_path': image_path})
                else:
                    print(f"  ⚠ 跳过")
                    
            except Exception as e:
                print(f"  ✗ 失败: {e}")
        
        return {'status': 'success', 'storyboards': storyboards}


class VideoGeneratorAgent:
    """智能体3: 视频生成"""
    
    def __init__(self, provider: str = "gemini"):
        self.name = "VideoGenerator"
        self.provider = provider
        if provider == "gemini":
            api_key = os.getenv('GEMINI_API_KEY')
            if api_key:
                self.client = genai.Client(api_key=api_key)
            else:
                self.client = None
        print(f"[{self.name}] 初始化完成")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行视频生成"""
        print(f"\n[{self.name}] 开始生成视频")
        
        script = input_data.get('script')
        output_dir = input_data.get('output_dir', 'output/videos')
        
        if not script:
            return {'status': 'error', 'video_clips': [], 'final_video': None}
        
        os.makedirs(output_dir, exist_ok=True)
        video_clips = []
        
        scenes = script.get('scenes', [])
        
        for scene in scenes:
            scene_id = scene['scene_id']
            description = scene['scene_description']
            
            print(f"  场景{scene_id}: {description[:50]}...")
            
            try:
                if self.provider == "gemini" and self.client:
                    response = self.client.models.generate_video(
                        model='veo-2.0-generate-001',
                        prompt=f"{description}. Cinematic advertising video."
                    )
                    
                    video_path = os.path.join(output_dir, f'scene_{scene_id}.mp4')
                    
                    if response.video:
                        with open(video_path, 'wb') as f:
                            f.write(response.video._video_bytes)
                        
                        print(f"  ✓ 已保存")
                        video_clips.append({'scene_id': scene_id, 'video_path': video_path})
                else:
                    print(f"  ⚠ 跳过")
                    
            except Exception as e:
                print(f"  ✗ 失败: {e}")
        
        # 拼接视频
        final_video = None
        if video_clips:
            try:
                import subprocess
                
                concat_file = os.path.join(output_dir, 'concat_list.txt')
                with open(concat_file, 'w', encoding='utf-8') as f:
                    for clip in sorted(video_clips, key=lambda x: x['scene_id']):
                        f.write(f"file '{os.path.abspath(clip['video_path'])}'\n")
                
                final_video = os.path.join(output_dir, 'final_video.mp4')
                
                cmd = ['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', concat_file, '-c', 'copy', final_video]
                
                result = subprocess.run(cmd, capture_output=True)
                
                if result.returncode == 0:
                    print(f"  ✓ 拼接成功")
                else:
                    final_video = None
                    
            except Exception as e:
                print(f"  ✗ 拼接失败: {e}")
        
        return {'status': 'success', 'video_clips': video_clips, 'final_video': final_video}


class VoiceoverAgent:
    """智能体4: 配音合成"""
    
    def __init__(self):
        self.name = "Voiceover"
        print(f"[{self.name}] 初始化完成")
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行配音生成"""
        print(f"\n[{self.name}] 开始生成配音")
        
        script = input_data.get('script')
        video_path = input_data.get('video_path')
        output_dir = input_data.get('output_dir', 'output/audio')
        
        if not script:
            return {'status': 'error', 'audio_path': None, 'final_video': None}
        
        os.makedirs(output_dir, exist_ok=True)
        
        # 提取旁白
        voiceover_texts = []
        for scene in script.get('scenes', []):
            if scene.get('voiceover'):
                voiceover_texts.append(scene['voiceover'])
        
        full_text = ' '.join(voiceover_texts)
        
        if not full_text:
            print(f"  ⚠ 无旁白内容")
            return {'status': 'success', 'audio_path': None, 'final_video': video_path}
        
        print(f"  旁白: {full_text[:60]}...")
        
        try:
            import edge_tts
            import asyncio
            
            audio_path = os.path.join(output_dir, 'voiceover.mp3')
            
            async def generate():
                communicate = edge_tts.Communicate(full_text, 'zh-CN-XiaoxiaoNeural')
                await communicate.save(audio_path)
            
            asyncio.run(generate())
            
            print(f"  ✓ 配音生成成功")
            
            # 合成到视频
            if video_path and os.path.exists(video_path):
                try:
                    import subprocess
                    
                    final_video = os.path.join(os.path.dirname(video_path), 'final_with_audio.mp4')
                    
                    cmd = [
                        'ffmpeg', '-y',
                        '-i', video_path,
                        '-i', audio_path,
                        '-c:v', 'copy',
                        '-c:a', 'aac',
                        '-map', '0:v:0',
                        '-map', '1:a:0',
                        '-shortest',
                        final_video
                    ]
                    
                    result = subprocess.run(cmd, capture_output=True)
                    
                    if result.returncode == 0:
                        print(f"  ✓ 合成成功")
                        return {'status': 'success', 'audio_path': audio_path, 'final_video': final_video}
                        
                except Exception as e:
                    print(f"  ✗ 合成失败: {e}")
            
            return {'status': 'success', 'audio_path': audio_path, 'final_video': video_path}
            
        except Exception as e:
            print(f"  ✗ 失败: {e}")
            return {'status': 'error', 'audio_path': None, 'final_video': None}
