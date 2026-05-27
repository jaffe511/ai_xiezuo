# 开发者指南

本文档提供 AI Novel Generator 的开发指南，包括环境设置、代码规范、测试指南和贡献流程。

## 开发环境设置

### 系统要求

- Python 3.8 或更高版本
- Git
- pip

### 安装依赖

1. 克隆仓库：
```bash
git clone https://github.com/yourusername/ai-novel-generator.git
cd ai-novel-generator
```

2. 创建虚拟环境（推荐）：
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows
```

3. 安装依赖：
```bash
pip install -r requirements.txt
pip install -e ".[dev]"
```

### 配置

1. 创建配置文件：
```bash
mkdir -p ~/.novel-gen
cat > ~/.novel-gen/config.yaml << EOF
api_key: "your-anthropic-api-key"
model: "claude-3-5-sonnet-20241022"
max_tokens: 2000
temperature: 0.7
context_window: 100000
EOF
```

2. 或设置环境变量：
```bash
export ANTHROPIC_API_KEY="your-anthropic-api-key"
```

## 代码规范

### Python 代码风格

本项目使用以下工具确保代码质量：

- **Black** - 代码格式化
- **Ruff** - 代码检查
- **MyPy** - 类型检查

### 格式化代码

```bash
black novel_gen tests
```

### 检查代码

```bash
ruff check novel_gen tests
```

### 类型检查

```bash
mypy novel_gen
```

### 代码提交前检查

建议在提交代码前运行以下命令：

```bash
# 格式化
black novel_gen tests

# 检查
ruff check novel_gen tests

# 类型检查
mypy novel_gen

# 运行测试
pytest
```

## 项目结构

```
ai-novel-generator/
├── novel_gen/           # 主要源代码
│   ├── __init__.py
│   ├── cli.py          # 命令行接口
│   ├── generators.py   # 生成器
│   ├── api_client.py   # API 客户端
│   ├── context.py      # 上下文管理
│   ├── config.py       # 配置管理
│   ├── exceptions.py   # 异常定义
│   ├── output.py       # 输出格式化
│   ├── auto_detection.py # 自动检测
│   └── zhuque.py       # 朱雀 AI 检测
├── tests/              # 测试代码
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_generators.py
│   ├── test_api_client.py
│   └── ...
├── docs/               # 项目文档
│   ├── INDEX.md
│   ├── ARCHITECTURE.md
│   └── ...
├── .monkeycode/        # AI 辅助文件
│   └── specs/
├── requirements.txt    # 依赖列表
├── pyproject.toml     # 项目配置
└── README.md          # 项目说明
```

## 测试指南

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_models.py

# 运行特定测试
pytest tests/test_models.py::test_generation_result

# 显示详细输出
pytest -v

# 显示代码覆盖率
pytest --cov=novel_gen --cov-report=html
```

### 编写测试

测试文件应放在 `tests/` 目录下，命名规范为 `test_<module_name>.py`。

```python
import pytest
from novel_gen.models import GenerationResult

def test_generation_result_creation():
    result = GenerationResult(
        content="测试内容",
        mode="continue"
    )
    assert result.content == "测试内容"
    assert result.mode == "continue"
    assert result.timestamp is not None
```

### 测试规范

1. 使用描述性的测试名称
2. 测试应该独立且可重复运行
3. 使用 fixture 进行必要的设置
4. 保持测试简单和专注

## 贡献流程

### 报告问题

在 GitHub Issues 中报告问题，请提供：
- 清晰的问题描述
- 复现步骤
- 预期行为
- 实际行为
- 环境信息（Python 版本、操作系统等）

### 提交 Pull Request

1. Fork 项目
2. 创建功能分支：
```bash
git checkout -b feature/your-feature-name
```

3. 进行更改并确保：
   - 代码通过所有测试
   - 代码符合代码规范
   - 更新了相关文档

4. 提交更改：
```bash
git add .
git commit -m "feat: 添加新功能描述"
```

5. 推送到分支：
```bash
git push origin feature/your-feature-name
```

6. 创建 Pull Request

### 提交信息规范

使用语义化提交信息：

- `feat:` 新功能
- `fix:` Bug 修复
- `docs:` 文档更新
- `style:` 代码格式调整
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

示例：
```
feat: 添加世界观生成功能

实现了世界观生成器，支持：
- 自动生成时代背景
- 创建地理环境设定
- 定义社会制度
- 构建魔法/科技系统
```

## 开发指南

### 添加新的生成模式

1. 在 `novel_gen/generators.py` 中创建新的生成器类
2. 继承 `Generator` 抽象基类
3. 实现 `build_prompt()` 和 `generate()` 方法
4. 在 CLI 参数解析器中添加新模式
5. 在生成器工厂中添加创建逻辑
6. 编写单元测试

### 添加新的 API 客户端

1. 创建新的客户端文件（如 `novel_gen/zhuque.py`）
2. 实现必要的 API 调用方法
3. 添加错误处理
4. 编写单元测试（使用 Mock）

### 扩展上下文管理

1. 在 `novel_gen/context.py` 中添加新方法
2. 实现新的上下文管理策略
3. 更新数据模型（如果需要）
4. 编写集成测试

## 常见问题

### 如何调试 API 调用？

启用详细日志：
```bash
novel-gen --mode continue --prompt "测试" --verbose
```

或在代码中设置：
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 如何处理 API 限流？

系统已内置重试机制，最多重试 3 次。可通过配置调整：
```yaml
max_retries: 5
retry_delay: 2  # 秒
```

### 如何提高生成质量？

1. 调整 `temperature` 参数（0.0-1.0）
2. 提供更详细的提示词
3. 使用上下文管理保持连贯性
4. 使用自动检测和重试机制

## 许可证

本项目采用 MIT License。贡献的代码将包含在项目许可证中。

## 联系方式

- 项目主页：https://github.com/yourusername/ai-novel-generator
- 问题反馈：https://github.com/yourusername/ai-novel-generator/issues
- 功能建议：https://github.com/yourusername/ai-novel-generator/discussions

---

**最后更新**: 2026-05-27