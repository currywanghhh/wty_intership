# 🎬 广告视频生成系统

基于 **Google ADK** 框架的AI广告视频生成系统，使用4个智能体协作完成脚本、故事板、视频、配音的全流程生成。

---

## ✨ 特色

- 🤖 **4个智能体协作**：ScriptWriter → Storyboard → VideoGenerator → Voiceover
- 🎨 **AI全流程**：Gemini脚本 + Imagen3图片 + Veo2视频 + Edge-TTS配音
- 🔄 **双模型支持**：在线Gemini API 或本地Ollama
- 📊 **Django前端**：Web界面管理任务和查看结果
- ⚡ **极简设计**：核心代码 < 500行

---

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥（使用Gemini时）

```bash
# 设置环境变量
set GOOGLE_API_KEY=your_api_key_here
```

或使用本地Ollama（无需API密钥）:

```bash
# 安装并启动Ollama
ollama serve
ollama pull qwen2.5:14b
```

### 3. 运行系统

**方式1：命令行**

```bash
# 使用Gemini
python ad_pipeline.py -t "智能手表" -d 30 -p gemini

# 使用Ollama
python ad_pipeline.py -t "智能手表" -d 30 -p ollama -m qwen2.5:14b
```

**方式2：Django Web界面**

```bash
# 启动Django服务
python manage.py runserver

# 浏览器访问
http://127.0.0.1:8000/
```

---

## 📂 项目结构

```
demo_ADK/
├── ad_agents.py         # 4个智能体（~220行）
├── ad_pipeline.py       # 流水线编排（~100行）
├── manage.py            # Django入口
├── requirements.txt     # 依赖列表
├── db.sqlite3          # SQLite数据库
│
├── video_app/          # Django应用
│   ├── models.py       # VideoTask模型
│   ├── views.py        # 视图函数（~150行）
│   └── urls.py         # 路由配置
│
├── templates/          # HTML模板
│   ├── base.html
│   ├── index.html      # 主页（创建任务）
│   └── task_detail.html # 任务详情
│
└── output/             # 输出目录
    ├── videos/         # 生成的视频
    ├── audio/          # 音频文件
    └── subtitles/      # 字幕文件
```

---

## 🤖 4个智能体

### 1️⃣ ScriptWriterAgent
- **功能**：编写广告脚本
- **输入**：广告主题、时长
- **输出**：JSON格式脚本（场景、字幕、旁白）

### 2️⃣ StoryboardAgent
- **功能**：生成故事板图片
- **模型**：Imagen 3 (16:9)
- **输出**：每个场景的分镜图片

### 3️⃣ VideoGeneratorAgent
- **功能**：生成视频片段并拼接
- **模型**：Veo 2 (5秒片段)
- **工具**：FFmpeg拼接

### 4️⃣ VoiceoverAgent
- **功能**：配音和字幕合成
- **工具**：Edge-TTS + FFmpeg
- **输出**：带配音和字幕的完整视频

---

## 🛠️ 命令行参数

```bash
python ad_pipeline.py [选项]

必需参数:
  -t, --theme TEXT        广告主题

可选参数:
  -d, --duration INT      时长（秒），默认30
  -p, --provider TEXT     LLM提供者：gemini 或 ollama，默认gemini
  -m, --model TEXT        模型名称（ollama时指定，如 qwen2.5:14b）
  -o, --output TEXT       输出目录，默认 output/ads
```

---

## 💻 Django API

### 创建任务
```http
POST /create_task/
Content-Type: application/json

{
  "theme": "智能手表",
  "duration": 30,
  "provider": "gemini",
  "model": null
}
```

### 查询状态
```http
GET /status/<task_id>/
```

---

## 📝 依赖要求

- Python 3.9+
- FFmpeg（视频处理）
- Django 4.2+
- google-genai（Google ADK）
- edge-tts（配音）
- requests（HTTP请求）

---

## 🔧 配置说明

### Gemini API
- 需要Google API密钥
- 支持：Imagen 3、Veo 2、Gemini Pro

### Ollama（本地）
- 免费、开源
- 推荐模型：qwen2.5:14b, llama3.1:8b
- 仅支持文本生成（图片和视频仍需Gemini）

---

## 📖 使用示例

### 示例1：生成智能手表广告

```bash
python ad_pipeline.py -t "智能手表" -d 30 -p gemini
```

**生成内容**：
- 3-5个场景的广告脚本
- 每个场景的故事板图片
- 5秒视频片段（拼接成30秒）
- 配音和字幕

### 示例2：使用Ollama本地模型

```bash
# 先启动Ollama
ollama serve

# 生成视频
python ad_pipeline.py -t "咖啡店" -d 20 -p ollama -m qwen2.5:14b
```

---

## 🎯 输出示例

```
output/ads/task_20240115_123456/
├── script.json              # 脚本JSON
├── storyboard_scene1.jpg    # 场景1分镜图
├── storyboard_scene2.jpg    # 场景2分镜图
├── video_scene1.mp4         # 场景1视频
├── video_scene2.mp4         # 场景2视频
├── merged_video.mp4         # 拼接后的视频
├── audio.mp3                # 配音音频
└── final_video.mp4          # 最终成品 ✅
```

---

## ⚠️ 注意事项

1. **API密钥**：使用Gemini需要有效的API密钥
2. **FFmpeg**：必须安装并添加到PATH
3. **网络**：Imagen和Veo需要稳定网络连接
4. **时长限制**：Veo 2单次生成最长5秒，长视频需拼接
5. **成本**：Gemini API按使用量收费

---

## 🐛 常见问题

### Q: 如何切换模型？
**A**: 使用 `-p ollama` 切换到本地模型，或保持默认使用Gemini。

### Q: 视频生成失败？
**A**: 检查：
1. API密钥是否有效
2. FFmpeg是否安装
3. 网络连接是否正常

### Q: 如何加快生成速度？
**A**: 使用Ollama本地模型（脚本生成更快），减少视频时长。

---

## 📄 许可证

MIT License

---

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

**简单、高效、智能的广告视频生成系统** 🎬
