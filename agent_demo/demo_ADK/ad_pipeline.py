"""
广告视频生成流水线 - 精简版
"""
import os
import time
from typing import Dict, Any
from ad_agents import ScriptWriterAgent, StoryboardAgent, VideoGeneratorAgent, VoiceoverAgent


class AdVideoPipeline:
    """广告视频生成流水线"""
    
    def __init__(self, provider: str = "gemini", model: str = None):
        print("="*60)
        print("初始化广告视频生成流水线")
        print("="*60)
        
        self.provider = provider
        self.script_agent = ScriptWriterAgent(provider, model)
        self.storyboard_agent = StoryboardAgent(provider)
        self.video_agent = VideoGeneratorAgent(provider)
        self.voiceover_agent = VoiceoverAgent()
        
        print("\n✓ 流水线初始化完成")
    
    def run(self, theme: str, duration: int = 30, output_dir: str = "output/ads") -> Dict[str, Any]:
        """运行流水线"""
        start_time = time.time()
        
        print(f"\n{'='*60}")
        print(f"开始生成广告视频")
        print(f"{'='*60}")
        print(f"主题: {theme}")
        print(f"时长: {duration}秒")
        
        # 创建输出目录
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        task_dir = os.path.join(output_dir, f"ad_{timestamp}")
        
        os.makedirs(f"{task_dir}/storyboards", exist_ok=True)
        os.makedirs(f"{task_dir}/videos", exist_ok=True)
        os.makedirs(f"{task_dir}/audio", exist_ok=True)
        
        result = {
            'status': 'error',
            'script': None,
            'final_video': None,
            'execution_time': 0
        }
        
        try:
            # 步骤1: 生成脚本
            step1 = self.script_agent.execute({
                'theme': theme,
                'duration': duration
            })
            
            if step1['status'] != 'success':
                result['message'] = '脚本生成失败'
                return result
            
            script = step1['script']
            result['script'] = script
            
            # 步骤2: 生成分镜图
            step2 = self.storyboard_agent.execute({
                'script': script,
                'output_dir': f"{task_dir}/storyboards"
            })
            
            storyboards = step2.get('storyboards', [])
            
            # 如果没有生成图片，给出提示
            if not storyboards:
                print("⚠️  提示: 图片生成需要 GOOGLE_API_KEY (Imagen 3)")
            
            # 步骤3: 生成视频
            step3 = self.video_agent.execute({
                'script': script,
                'storyboards': storyboards,
                'output_dir': f"{task_dir}/videos"
            })
            
            base_video = step3.get('final_video')
            
            # 如果没有生成视频，给出提示
            if not base_video:
                print("⚠️  提示: 视频生成需要 GOOGLE_API_KEY (Veo 2)")
            
            # 步骤4: 生成配音
            step4 = self.voiceover_agent.execute({
                'script': script,
                'video_path': base_video,
                'output_dir': f"{task_dir}/audio"
            })
            
            result['final_video'] = step4.get('final_video') or base_video
            result['execution_time'] = time.time() - start_time
            
            # 即使视频未生成，只要有脚本就算部分成功
            if script:
                result['status'] = 'success'
                result['message'] = '脚本生成成功' + ('（视频生成需要API密钥）' if not base_video else '')
            else:
                result['status'] = 'failed'
                result['message'] = '脚本生成失败'
            
            print(f"\n{'='*60}")
            if result['final_video']:
                print(f"✓ 广告视频生成完成")
            else:
                print(f"✓ 广告脚本生成完成（视频生成需要 GOOGLE_API_KEY）")
            print(f"执行时间: {result['execution_time']:.2f}秒")
            print(f"最终视频: {result['final_video'] or '未生成'}")
            
            return result
            
        except Exception as e:
            result['message'] = f'失败: {str(e)}'
            result['execution_time'] = time.time() - start_time
            print(f"\n✗ 流水线执行失败: {str(e)}")
            return result


def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='广告视频生成系统')
    parser.add_argument('-t', '--theme', required=True, help='广告主题')
    parser.add_argument('-d', '--duration', type=int, default=30, help='时长（秒）')
    parser.add_argument('-p', '--provider', default='gemini', choices=['gemini', 'ollama'], help='LLM提供者')
    parser.add_argument('-m', '--model', default=None, help='模型名称')
    parser.add_argument('-o', '--output', default='output/ads', help='输出目录')
    
    args = parser.parse_args()
    
    pipeline = AdVideoPipeline(provider=args.provider, model=args.model)
    
    result = pipeline.run(
        theme=args.theme,
        duration=args.duration,
        output_dir=args.output
    )
    
    if result['status'] == 'success':
        print(f"\n✓ 成功！视频: {result['final_video']}")
    else:
        print(f"\n✗ 失败: {result.get('message', '未知错误')}")


if __name__ == "__main__":
    main()
