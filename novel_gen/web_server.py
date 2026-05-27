"""
Web 服务器模块

提供 AI Novel Generator 的 Web 界面
"""

import asyncio
import json
import logging
import os
from typing import Optional

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from novel_gen.config import ConfigManager
from novel_gen.volcengine_client import VolcengineAPIClient
from novel_gen.generators import (
    ContinueGenerator,
    OutlineGenerator,
    CustomGenerator,
    SerialGenerator,
    WorldBuildingGenerator,
    CharacterGenerator,
    PlotGenerator,
    AIDetectorRemovalGenerator,
    AIDeduplicationGenerator
)
from novel_gen.context import ContextManager
from novel_gen.output import OutputFormatter


# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(title="AI Novel Generator", version="1.0.0")

# 配置模板和静态文件
current_dir = os.path.dirname(os.path.abspath(__file__))
templates_dir = os.path.join(current_dir, "web")
static_dir = os.path.join(templates_dir, "static")

# 重新创建模板环境，避免缓存问题
import jinja2
template_env = jinja2.Environment(
    loader=jinja2.FileSystemLoader(templates_dir),
    autoescape=True,
    auto_reload=False,  # 禁用自动重载
    cache_size=0,  # 禁用缓存以避免问题
    enable_async=False  # 禁用异步模式
)

try:
    templates = Jinja2Templates(env=template_env)
    logger.info(f"模板系统初始化成功，模板目录: {templates_dir}")
except Exception as e:
    logger.error(f"模板系统初始化失败: {e}")
    # 备选方案：使用默认模板
    templates = Jinja2Templates(directory=templates_dir)

# 挂载静态文件
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# 加载配置
config = ConfigManager()

# 创建 API 客户端
api_client = VolcengineAPIClient(
    api_key=config.get('api_key'),
    model=config.get('model')
)


class GenerationRequest(BaseModel):
    """生成请求模型"""
    mode: str
    prompt: str
    style: Optional[str] = None
    characters: Optional[str] = None
    background: Optional[str] = None
    chapters: Optional[int] = None
    intensity: Optional[str] = None  # 降重强度：light, medium, heavy
    max_tokens: Optional[int] = None


class GenerationResponse(BaseModel):
    """生成响应模型"""
    success: bool
    content: Optional[str] = None
    mode: str
    error: Optional[str] = None
    usage: Optional[dict] = None


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """主页"""
    try:
        # 直接读取simple_index.html文件内容
        template_path = os.path.join(templates_dir, "simple_index.html")
        
        if not os.path.exists(template_path):
            logger.error(f"模板文件不存在: {template_path}")
            raise HTTPException(status_code=404, detail="模板文件不存在")
        
        # 读取模板文件
        with open(template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        # 确保配置值是字符串格式
        model_value = config.get('model')
        provider_value = config.get('api_provider', 'volcengine')
        
        # 如果值是字典或复杂类型，转换为字符串
        if isinstance(model_value, dict):
            model_value = str(model_value.get('name', model_value))
        elif not isinstance(model_value, str):
            model_value = str(model_value)
            
        if isinstance(provider_value, dict):
            provider_value = str(provider_value.get('name', provider_value))
        elif not isinstance(provider_value, str):
            provider_value = str(provider_value)
        
        # 使用模板内容直接渲染
        from jinja2 import Template
        template = Template(template_content)
        html_content = template.render(
            title="AI Novel Generator",
            model=model_value,
            api_provider=provider_value
        )
        
        return HTMLResponse(content=html_content)
        
    except Exception as e:
        logger.error(f"主页渲染失败: {str(e)}")
        import traceback
        logger.error(f"详细错误: {traceback.format_exc()}")
        
        # 返回简单的HTML作为备选
        return HTMLResponse(content=f"""
        <!DOCTYPE html>
        <html>
        <head><title>AI Novel Generator</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }}
            .header {{ background: white; padding: 24px; border-radius: 12px; margin-bottom: 24px; }}
            .status {{ display: flex; gap: 16px; margin-top: 12px; }}
            .status span {{ padding: 6px 12px; background: #f3f4f6; border-radius: 6px; }}
            .main {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
            .panel {{ background: white; padding: 20px; border-radius: 12px; }}
            .form-group {{ margin-bottom: 16px; }}
            label {{ display: block; margin-bottom: 8px; font-weight: 500; }}
            input, select, textarea {{ width: 100%; padding: 8px; border: 1px solid #e5e7eb; border-radius: 4px; }}
            button {{ padding: 10px 20px; background: #6366f1; color: white; border: none; border-radius: 4px; cursor: pointer; }}
            button:disabled {{ background: #9ca3af; }}
            .result {{ min-height: 300px; padding: 20px; border: 1px solid #e5e7eb; border-radius: 4px; }}
        </style>
        </head>
        <body>
            <div class="header">
                <h1>🎭 AI Novel Generator</h1>
                <div class="status">
                    <span>模型: {model_value}</span>
                    <span>{provider_value}</span>
                </div>
            </div>
            <div class="main">
                <div class="panel">
                    <h2>生成设置</h2>
                    <form id="generateForm">
                        <div class="form-group">
                            <label>生成模式</label>
                            <select id="mode" name="mode">
                                <option value="continue">续写模式</option>
                                <option value="outline">大纲生成</option>
                                <option value="custom">自定义生成</option>
                                <option value="world-building">世界观构建</option>
                                <option value="character">角色设计</option>
                                <option value="plot">情节设计</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>提示词</label>
                            <textarea id="prompt" name="prompt" rows="4" placeholder="输入您的创作提示..." required></textarea>
                        </div>
                        <div class="form-group">
                            <label>风格 (可选)</label>
                            <input type="text" id="style" name="style" placeholder="如：现代小说、科幻悬疑">
                        </div>
                        <button type="submit" id="generateBtn">🚀 开始生成</button>
                    </form>
                </div>
                <div class="panel">
                    <h2>生成结果</h2>
                    <div class="result" id="resultContent">✨ 生成的内容将在这里显示</div>
                </div>
            </div>
            <script>
                document.getElementById('generateForm').addEventListener('submit', async function(e) {{
                    e.preventDefault();
                    const formData = new FormData(e.target);
                    const data = {{
                        mode: formData.get('mode'),
                        prompt: formData.get('prompt'),
                        style: formData.get('style')
                    }};
                    
                    const btn = document.getElementById('generateBtn');
                    const result = document.getElementById('resultContent');
                    
                    btn.disabled = true;
                    btn.textContent = '⏳ 生成中...';
                    result.textContent = '正在生成内容，请稍候...';
                    
                    try {{
                        const response = await fetch('/api/generate', {{
                            method: 'POST',
                            headers: {{'Content-Type': 'application/json'}},
                            body: JSON.stringify(data)
                        }});
                        const result = await response.json();
                        
                        if (result.success) {{
                            result.textContent = result.content;
                        }} else {{
                            result.textContent = '生成失败: ' + result.error;
                        }}
                    }} catch (error) {{
                        result.textContent = '请求失败: ' + error.message;
                    }} finally {{
                        btn.disabled = false;
                        btn.textContent = '🚀 开始生成';
                    }}
                }});
            </script>
        </body>
        </html>
        """)
        # 返回简单的 HTML 作为备选
        return f"""
        <!DOCTYPE html>
        <html>
        <head><title>AI Novel Generator</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }}
            .header {{ background: white; padding: 24px; border-radius: 12px; margin-bottom: 24px; }}
            .status {{ display: flex; gap: 16px; margin-top: 12px; }}
            .status span {{ padding: 6px 12px; background: #f3f4f6; border-radius: 6px; }}
            .main {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
            .panel {{ background: white; padding: 20px; border-radius: 12px; }}
            .form-group {{ margin-bottom: 16px; }}
            label {{ display: block; margin-bottom: 8px; font-weight: 500; }}
            input, select, textarea {{ width: 100%; padding: 8px; border: 1px solid #e5e7eb; border-radius: 4px; }}
            button {{ padding: 10px 20px; background: #6366f1; color: white; border: none; border-radius: 4px; cursor: pointer; }}
            button:disabled {{ background: #9ca3af; }}
            .result {{ min-height: 300px; padding: 20px; border: 1px solid #e5e7eb; border-radius: 4px; }}
        </style>
        </head>
        <body>
            <div class="header">
                <h1>🎭 AI Novel Generator</h1>
                <div class="status">
                    <span>模型: {config.get('model')}</span>
                    <span>{config.get('api_provider', 'volcengine')}</span>
                </div>
            </div>
            <div class="main">
                <div class="panel">
                    <h2>生成设置</h2>
                    <form id="generateForm">
                        <div class="form-group">
                            <label>生成模式</label>
                            <select id="mode" name="mode">
                                <option value="continue">续写模式</option>
                                <option value="outline">大纲生成</option>
                                <option value="custom">自定义生成</option>
                                <option value="world-building">世界观构建</option>
                                <option value="character">角色设计</option>
                                <option value="plot">情节设计</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>提示词</label>
                            <textarea id="prompt" name="prompt" rows="4" placeholder="输入您的创作提示..." required></textarea>
                        </div>
                        <div class="form-group">
                            <label>风格 (可选)</label>
                            <input type="text" id="style" name="style" placeholder="如：现代小说、科幻悬疑">
                        </div>
                        <button type="submit" id="generateBtn">🚀 开始生成</button>
                    </form>
                </div>
                <div class="panel">
                    <h2>生成结果</h2>
                    <div class="result" id="resultContent">✨ 生成的内容将在这里显示</div>
                </div>
            </div>
            <script>
                document.getElementById('generateForm').addEventListener('submit', async function(e) {{
                    e.preventDefault();
                    const formData = new FormData(e.target);
                    const data = {{
                        mode: formData.get('mode'),
                        prompt: formData.get('prompt'),
                        style: formData.get('style') || null
                    }};
                    
                    document.getElementById('generateBtn').disabled = true;
                    document.getElementById('generateBtn').textContent = '生成中...';
                    
                    try {{
                        const response = await fetch('/api/generate', {{
                            method: 'POST',
                            headers: {{ 'Content-Type': 'application/json' }},
                            body: JSON.stringify(data)
                        }});
                        const result = await response.json();
                        if (result.success) {{
                            document.getElementById('resultContent').innerHTML = result.content.replace(/\\n/g, '<br>');
                        }} else {{
                            document.getElementById('resultContent').textContent = '错误: ' + result.error;
                        }}
                    }} catch (error) {{
                        document.getElementById('resultContent').textContent = '错误: ' + error.message;
                    }} finally {{
                        document.getElementById('generateBtn').disabled = false;
                        document.getElementById('generateBtn').textContent = '🚀 开始生成';
                    }}
                }});
            </script>
        </body>
        </html>
        """


@app.post("/api/generate", response_model=GenerationResponse)
async def generate_content(request_data: GenerationRequest):
    """生成内容 API"""
    try:
        logger.info(f"收到生成请求: mode={request_data.mode}, prompt={request_data.prompt[:50]}...")
        
        # 根据模式创建生成器
        generator = None
        
        if request_data.mode == "continue":
            generator = ContinueGenerator(api_client)
        elif request_data.mode == "outline":
            generator = OutlineGenerator(api_client)
        elif request_data.mode == "custom":
            generator = CustomGenerator(api_client)
        elif request_data.mode == "world-building":
            generator = WorldBuildingGenerator(api_client)
        elif request_data.mode == "character":
            generator = CharacterGenerator(api_client)
        elif request_data.mode == "plot":
            generator = PlotGenerator(api_client)
        elif request_data.mode == "ai-detector-removal":
            generator = AIDetectorRemovalGenerator(api_client)
        elif request_data.mode == "ai-deduplication":
            generator = AIDeduplicationGenerator(api_client)
        else:
            raise HTTPException(status_code=400, detail=f"不支持的生成模式: {request_data.mode}")
        
        # 创建参数对象
        from argparse import Namespace
        args = Namespace(
            prompt=request_data.prompt,
            style=request_data.style or "现代小说",
            characters=request_data.characters or "",
            background=request_data.background or "",
            chapters=request_data.chapters or 10,
            intensity=request_data.intensity or "medium"
        )
        
        # 生成内容
        result = await asyncio.to_thread(generator.generate, args)
        
        return GenerationResponse(
            success=True,
            content=result.content,
            mode=result.mode,
            usage={"mode": result.mode}
        )
        
    except Exception as e:
        logger.error(f"生成失败: {str(e)}")
        return GenerationResponse(
            success=False,
            mode=request_data.mode,
            error=str(e)
        )


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "model": config.get('model'),
        "api_provider": config.get('api_provider', 'volcengine')
    }


@app.get("/api/config")
async def get_config():
    """获取配置信息"""
    return {
        "model": config.get('model'),
        "api_provider": config.get('api_provider', 'volcengine'),
        "max_tokens": config.get('max_tokens'),
        "temperature": config.get('temperature')
    }


def start_server(host: str = "0.0.0.0", port: int = 8000):
    """启动 Web 服务器"""
    import uvicorn
    
    logger.info(f"启动 AI Novel Generator Web 服务器...")
    logger.info(f"访问地址: http://{host}:{port}")
    
    uvicorn.run(
        "novel_gen.web_server:app",
        host=host,
        port=port,
        reload=False,
        log_level="info"
    )


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='启动 AI Novel Generator Web 服务器')
    parser.add_argument('--host', default='0.0.0.0', help='服务器地址')
    parser.add_argument('--port', type=int, default=8000, help='服务器端口')
    args = parser.parse_args()
    start_server(host=args.host, port=args.port)