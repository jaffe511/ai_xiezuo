# AI Novel Generator Web 界面

## 快速开始

### 启动 Web 服务器

```bash
# 方法 1: 直接启动
python3 -m novel_gen.web_server --host 0.0.0.0 --port 8000

# 方法 2: 使用启动脚本
./start_web.sh

# 方法 3: 在后台启动
nohup python3 -m novel_gen.web_server --host 0.0.0.0 --port 8000 > web_server.log 2>&1 &
```

### 访问 Web 界面

在浏览器中打开: `http://localhost:8000`

## 功能说明

### 支持的生成模式

1. **续写模式** - 基于故事开头续写内容
2. **大纲生成** - 生成完整的故事大纲
3. **自定义生成** - 根据自定义参数生成内容
4. **世界观构建** - 创建完整的世界观设定
5. **角色设计** - 设计详细的角色信息
6. **情节设计** - 构思故事情节和剧情发展

### Web 界面功能

- 🎨 **现代化界面**: 响应式设计，支持移动设备
- 🚀 **实时生成**: 点击按钮立即生成内容
- 📋 **一键复制**: 方便复制生成的内容
- 💾 **文件下载**: 支持下载为 TXT 文件
- 🔄 **多种模式**: 支持6种不同的生成模式
- 📊 **状态显示**: 显示当前模型和 API 提供商

## API 端点

### 生成内容
```
POST /api/generate
Content-Type: application/json

{
  "mode": "continue",
  "prompt": "夜色如墨...",
  "style": "现代小说",
  "characters": "主要角色描述",
  "background": "故事背景"
}
```

### 健康检查
```
GET /api/health
```

### 配置信息
```
GET /api/config
```

## 配置

### 环境变量
- `ANTHROPIC_API_KEY`: Anthropic API 密钥
- `VOLCENGINE_API_KEY`: 火山引擎 API 密钥

### 配置文件
配置文件位置: `~/.novel-gen/config.yaml`

```yaml
api_provider: "volcengine"  # 或 "anthropic"
api_key: "your-api-key"
model: "deepseek-v4-flash-260425"
max_tokens: 2000
temperature: 0.7
```

## 故障排除

### 端口被占用
```bash
# 检查端口占用
lsof -i :8000

# 更换端口
python3 -m novel_gen.web_server --port 8001
```

### 模板加载失败
如果看到简化界面，可能是模板加载失败。检查:
1. 模板文件是否存在: `novel_gen/web/simple_index.html`
2. 文件权限是否正确
3. 查看服务器日志了解详细错误

### API 调用失败
1. 检查 API 密钥配置
2. 确认网络连接正常
3. 查看 API 服务状态
4. 检查日志文件: `web_server.log`

## 性能优化

### 生产环境部署
```bash
# 使用 gunicorn + uvicorn workers
pip install gunicorn
gunicorn novel_gen.web_server:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Nginx 反向代理
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 技术栈

- **后端**: FastAPI + Python 3.11
- **前端**: HTML5 + CSS3 + JavaScript (Vanilla)
- **模板引擎**: Jinja2
- **API**: 火山引擎 DeepSeek / Anthropic Claude
- **服务器**: Uvicorn

## 开发

### 添加新的生成模式

1. 在 `novel_gen/generators.py` 中添加新的生成器类
2. 在 `novel_gen/web_server.py` 中注册新模式
3. 在 Web 界面的下拉菜单中添加选项

### 自定义界面

- 修改 `novel_gen/web/simple_index.html`
- 更新 `novel_gen/web/static/css/style.css`
- 添加新的 JavaScript 功能到 `novel_gen/web/static/js/app.js`

## 许可证

MIT License
