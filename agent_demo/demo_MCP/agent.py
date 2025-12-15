import os
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioConnectionParams, StdioServerParameters
from google.adk.models.lite_llm import LiteLLM

# 使用原始字符串处理Windows路径
TARGET_FOLDER_PATH = r"D:\ml-ollama\TopAgent\mcpServe"

# 验证路径是否存在
if not os.path.exists(TARGET_FOLDER_PATH):
    raise ValueError(f"目标路径不存在: {TARGET_FOLDER_PATH}")

root_agent = LlmAgent(
    model=LiteLLM(model="deepseek/deepseek-chat"),
    name="filesystem_assistant_agent",
    instruction='帮助用户管理他们的文件。你可以列出文件、读取文件。你还拥有八字排盘的能力以及调用网络搜索的能力。',
    tools=[
        MCPToolset(
            # 关键修复：将参数包装在server_params对象中
            connection_params=StdioConnectionParams(
                timeout=15,
            ),
            server_params=StdioServerParameters(
                command="npx",
                args=[
                    "-y",
                    "@modelcontextprotocol/server-filesystem",
                    TARGET_FOLDER_PATH
                ],
            ),
            # 可选：仅暴露必要工具
            # tool_filter=['list-directory', 'read-file']
        ),
        MCPToolset(
            connection_params=StdioConnectionParams(
            ),
            server_params=StdioServerParameters(
                command="npx",
                args=["bazi-mcp"]  # 确保已安装 npm install -g bazi-mcp
            ),
        ),
        MCPToolset(
            connection_params=StdioConnectionParams(
                timeout=30,
            ),
            server_params=StdioServerParameters(
                command="npx",
                args=["-y", "g-search-mcp"]  # 确保已全局安装
            ),
        ),
    ]
) 