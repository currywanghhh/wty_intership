# 🎬 广告视频生成系统 - 快速启动指南

## ✅ 系统简化完成

已成功简化系统，删除所有不必要的功能和文件：

### 📊 代码量统计
- **ad_agents.py**: 321行（4个智能体）
- **ad_pipeline.py**: 130行（流水线编排）
- **views.py**: 136行（Django视图）
- **总计**: ~587行核心代码

### 🎯 核心功能
1. ✅ 支持双模型：Gemini (在线) + Ollama (本地)
2. ✅ 4个智能体协作：ScriptWriter → Storyboard → VideoGenerator → Voiceover
3. ✅ Django Web界面：任务管理和结果查看
4. ✅ 命令行支持：快速生成测试

---

## 🚀 快速开始

### 1. 环境检查
```bash
python check_env.py
```

应该看到：
```
✅ Python版本: 3.10+
✅ 依赖包已安装
✅ FFmpeg可用
✅ Ollama服务运行中（或Gemini API密钥已设置）
```

### 2. 使用Ollama本地模型（推荐）

```bash
# 启动Ollama服务
ollama serve

# 下载模型（如果还没有）
ollama pull qwen2.5:14b

# 生成广告视频
python ad_pipeline.py -t "智能手表" -d 30 -p ollama -m qwen2.5:14b
```

### 3. 使用Gemini在线API

```bash
# 设置API密钥
$env:GOOGLE_API_KEY = "your_api_key_here"

# 生成广告视频
python ad_pipeline.py -t "智能手表" -d 30 -p gemini
```

### 4. 启动Web界面

```bash
# 运行Django服务器
python manage.py runserver

# 浏览器访问
http://127.0.0.1:8000/
```

---

## 📂 项目结构（简化后）

```
demo_ADK/
├── ad_agents.py          # 4个智能体（321行）
├── ad_pipeline.py        # 流水线编排（130行）
├── check_env.py          # 环境检查脚本
├── manage.py             # Django管理脚本
├── requirements.txt      # 依赖清单（简化）
├── README.md             # 完整文档
├── .env.example          # 环境变量示例
│
├── video_app/            # Django应用
│   ├── models.py
│   ├── views.py          # 视图函数（136行）
│   └── urls.py
│
├── templates/            # HTML模板（简化）
│   ├── base.html
│   ├── index.html        # 主页
│   └── task_detail.html  # 任务详情
│
└── output/               # 输出目录
    └── ads/              # 生成的广告视频
```

---

## 🎯 使用示例

### 示例1：咖啡店广告（本地Ollama）

```bash
python ad_pipeline.py -t "咖啡店" -d 20 -p ollama -m qwen2.5:14b
```

**输出**：
```
output/ads/task_20240115_123456/
├── script.json              # 脚本
├── storyboard_*.jpg         # 故事板
├── video_*.mp4              # 视频片段
└── final_video.mp4          # 最终成品 ✅
```

### 示例2：智能手表广告（Gemini API）

```bash
python ad_pipeline.py -t "智能手表" -d 30 -p gemini
```

### 示例3：Web界面创建任务

1. 访问 http://127.0.0.1:8000/
2. 填写表单：
   - 广告主题：智能手表
   - 视频时长：30秒
   - LLM提供者：Ollama
3. 点击"开始生成"
4. 查看结果页面，播放生成的视频

---

## 🔧 命令行参数

```bash
python ad_pipeline.py [选项]

必需参数:
  -t, --theme TEXT        广告主题（例如：智能手表、咖啡店）

可选参数:
  -d, --duration INT      视频时长（秒），默认30
  -p, --provider TEXT     LLM提供者，gemini 或 ollama，默认gemini
  -m, --model TEXT        模型名称（ollama时需要指定）
  -o, --output TEXT       输出目录，默认 output/ads
```

---

## 🌐 Web界面功能

### 首页 (/)
- 统计卡片：总任务数、成功数、失败数、运行中
- 创建任务表单：
  - 广告主题输入
  - 时长滑块（15-60秒）
  - 提供者选择（Gemini/Ollama）
  - 模型名称（Ollama时）
- 最近任务列表

### 任务详情 (/task/<task_id>/)
- 任务信息：ID、主题、状态、时间
- 视频播放器（成功时）
- 下载按钮
- 广告脚本内容
- 生成流程时间线

---

## ⚙️ 配置说明

### 使用Gemini（在线API）
1. 获取API密钥：https://makersuite.google.com/app/apikey
2. 设置环境变量：
   ```bash
   $env:GOOGLE_API_KEY = "your_key"
   ```
3. 运行命令：
   ```bash
   python ad_pipeline.py -t "主题" -p gemini
   ```

### 使用Ollama（本地免费）
1. 安装Ollama：https://ollama.ai/
2. 启动服务：
   ```bash
   ollama serve
   ```
3. 下载模型：
   ```bash
   ollama pull qwen2.5:14b
   ```
4. 运行命令：
   ```bash
   python ad_pipeline.py -t "主题" -p ollama -m qwen2.5:14b
   ```

---

## 📊 生成流程

```
用户输入主题 → 

Agent 1: ScriptWriterAgent
  ├─ 根据主题生成脚本
  ├─ 分解成多个场景
  └─ 输出 script.json
      ↓
Agent 2: StoryboardAgent
  ├─ 为每个场景生成故事板图片
  ├─ 使用 Imagen 3 (16:9)
  └─ 输出 storyboard_*.jpg
      ↓
Agent 3: VideoGeneratorAgent
  ├─ 根据故事板生成视频片段
  ├─ 使用 Veo 2 (5秒/片段)
  ├─ FFmpeg拼接成完整视频
  └─ 输出 merged_video.mp4
      ↓
Agent 4: VoiceoverAgent
  ├─ Edge-TTS生成配音
  ├─ FFmpeg合成音频和字幕
  └─ 输出 final_video.mp4 ✅
```

---

## 🐛 故障排查

### Q: 环境检查失败？
**A**: 运行 `python check_env.py` 查看具体问题：
- 缺少依赖：`pip install -r requirements.txt`
- FFmpeg未安装：下载并添加到PATH
- API密钥未设置：参考配置说明

### Q: Ollama连接失败？
**A**: 
1. 确认服务运行：`ollama serve`
2. 检查端口：http://localhost:11434
3. 查看模型列表：`ollama list`

### Q: Gemini API报错？
**A**:
1. 验证API密钥有效性
2. 检查网络连接
3. 确认API额度未超限

### Q: 视频生成失败？
**A**:
1. 检查FFmpeg是否安装：`ffmpeg -version`
2. 确认output目录有写入权限
3. 查看详细错误日志

---

## 📌 注意事项

1. **模型选择**：
   - Ollama：免费、快速、离线可用
   - Gemini：功能更强、生成质量更高、需要API密钥

2. **视频生成**：
   - Imagen和Veo需要Gemini API
   - 单次生成最长5秒，长视频需拼接
   - 网络稳定性很重要

3. **成本控制**：
   - Ollama完全免费（仅文本生成）
   - Gemini按使用量收费（图片+视频+文本）

4. **性能优化**：
   - 使用Ollama本地模型加速脚本生成
   - 减少视频时长降低生成时间
   - 并行生成多个场景（未实现）

---

## ✨ 系统特色

- 🎯 **极简设计**：核心代码仅587行
- 🔄 **双模型支持**：Gemini在线 + Ollama本地
- 🤖 **真正协作**：4个Agent顺序协作完成任务
- 🌐 **Web可视化**：Django前端管理和查看
- ⚡ **快速开发**：基于Google ADK框架

---

## 📞 技术支持

- 文档：README.md
- 环境检查：python check_env.py
- Web界面：http://127.0.0.1:8000/

**祝您使用愉快！** 🎉
