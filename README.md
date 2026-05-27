# AI Novel Generator

AI Novel Generator 是一个基于 Anthropic Claude API 的命令行工具，用于辅助小说创作。

## 功能特性

- **从开头续写**：基于故事开头自动续写后续内容
- **生成大纲**：根据主题生成详细的故事大纲
- **定制化生成**：支持角色、背景、风格等参数
- **长篇连载**：支持长篇小说创作，自动管理上下文
- **世界观生成**：自动生成完整的世界观设定
- **人物设定**：生成详细的角色描述
- **剧情设定**：生成故事的主要情节规划
- **自动审稿**：对文本进行语法、逻辑、连贯性检查
- **朱雀 AI 检测**：检测文本的原创性和 AI 生成特征
- **自动重试**：当 AI 生成概率超过阈值时自动重新生成

## 安装

### 使用 pip 安装

```bash
pip install -r requirements.txt
pip install -e .
```

### 开发环境安装

```bash
pip install -e ".[dev]"
```

## 配置

创建配置文件 `~/.novel-gen/config.yaml`：

```yaml
api_key: "your-anthropic-api-key"
model: "claude-3-5-sonnet-20241022"
max_tokens: 2000
temperature: 0.7
context_window: 100000
zhuque_api_key: "your-zhuque-api-key"  # 可选
zhuque_endpoint: "https://api.zhuque-ai.com"  # 可选
```

或设置环境变量：

```bash
export ANTHROPIC_API_KEY="your-anthropic-api-key"
export ZHUQUE_API_KEY="your-zhuque-api-key"  # 可选
```

## 使用

### 从开头续写

```bash
novel-gen --mode continue --prompt "在一个遥远的小镇，住着一位神秘的老人..." --output chapter1.txt
```

### 生成大纲

```bash
novel-gen --mode outline --prompt "科幻冒险故事" --chapters 10 --output outline.txt
```

### 长篇连载

```bash
novel-gen --mode serial --chapter 1 --prompt "第一章：意外的发现" --context-file context.json --output chapter1.txt
```

### 世界观生成

```bash
novel-gen --mode world-building --prompt "魔法世界" --world-type "奇幻" --output world.txt
```

### 人物设定

```bash
novel-gen --mode character --prompt "主角" --role "英雄" --output character.txt
```

### 剧情设定

```bash
novel-gen --mode plot --prompt "拯救世界" --story-type "冒险" --output plot.txt
```

### 自动审稿

```bash
novel-gen --mode review --input chapter1.txt --focus-areas grammar,logic
```

### 朱雀 AI 检测

```bash
novel-gen --mode detect --input chapter1.txt
```

### 自动重试配置

```bash
# 默认：AI 生成概率超过 20% 时重试，最多 3 次
novel-gen --mode serial --chapter 1 --prompt "第一章"

# 自定义阈值和重试次数
novel-gen --mode serial --chapter 1 --prompt "第一章" --detect-threshold 0.15 --max-retry 5

# 跳过检测
novel-gen --mode serial --chapter 1 --prompt "第一章" --skip-detect
```

## 开发

### 运行测试

```bash
pytest
```

### 代码格式化

```bash
black novel_gen tests
```

### 代码检查

```bash
ruff check novel_gen tests
```

### 类型检查

```bash
mypy novel_gen
```

## 许可证

MIT License