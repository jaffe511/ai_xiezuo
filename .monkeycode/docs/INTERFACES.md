# 接口文档

本文档定义了 AI Novel Generator 的主要接口、数据模型和类型定义。

## 数据模型

### GenerationResult

生成结果数据模型。

```python
@dataclass
class GenerationResult:
    content: str
    mode: str
    chapter: Optional[int] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    usage: Optional[Dict] = None
    detection_result: Optional['DetectionResult'] = None
```

**字段说明：**
- `content`: 生成的内容
- `mode`: 生成模式（continue, outline, custom, serial, world-building, character, plot）
- `chapter`: 章节编号（仅 serial 模式）
- `timestamp`: 生成时间戳
- `usage`: API 使用信息
- `detection_result`: 朱雀 AI 检测结果

### DetectionResult

朱雀 AI 检测结果数据模型。

```python
@dataclass
class DetectionResult:
    originality_score: float
    ai_probability: float
    similarity_analysis: str
    report: str
```

**字段说明：**
- `originality_score`: 原创性评分（0-1）
- `ai_probability`: AI 生成概率（0-1）
- `similarity_analysis`: 相似度分析文本
- `report`: 完整检测报告

### Chapter

章节数据模型。

```python
@dataclass
class Chapter:
    number: int
    content: str
    tokens: int
```

**字段说明：**
- `number`: 章节编号
- `content`: 章节内容
- `tokens`: 内容的 token 数量

### Context

上下文数据模型。

```python
@dataclass
class Context:
    summaries: List[str] = field(default_factory=list)
    history: List[Chapter] = field(default_factory=list)
```

**字段说明：**
- `summaries`: 摘要列表
- `history`: 章节历史列表

### ClaudeResponse

Claude API 响应数据模型。

```python
@dataclass
class ClaudeResponse:
    text: str
    usage: Dict
```

**字段说明：**
- `text`: 生成的文本
- `usage`: API 使用信息（包含 input_tokens 和 output_tokens）

## 核心接口

### Generator (抽象基类)

所有生成器的抽象基类。

```python
class Generator(ABC):
    def __init__(self, api_client: ClaudeAPIClient):
        self.api_client = api_client

    @abstractmethod
    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成内容的核心方法"""
        pass

    @abstractmethod
    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建发送给 Claude 的提示词"""
        pass
```

### ContextManager

上下文管理器接口。

```python
class ContextManager:
    def __init__(self, max_tokens: int = 100000):
        self.max_tokens = max_tokens
        self.history: List[Chapter] = []
        self.summaries: List[str] = []

    def add_content(self, content: str, chapter_num: int):
        """添加新章节内容"""
        pass

    def get_context(self) -> str:
        """获取当前上下文"""
        pass

    def summarize_if_needed(self):
        """如果上下文接近限制，进行摘要"""
        pass

    def save_to_file(self, filepath: str):
        """保存上下文到文件"""
        pass

    def load_from_file(self, filepath: str):
        """从文件加载上下文"""
        pass
```

### ClaudeAPIClient

Claude API 客户端接口。

```python
class ClaudeAPIClient:
    def __init__(self, api_key: str, model: str = 'claude-3-5-sonnet-20241022'):
        self.api_key = api_key
        self.model = model

    def generate(self, prompt: str, max_tokens: int = 2000, temperature: float = 0.7) -> ClaudeResponse:
        """生成内容"""
        pass
```

### AutoDetectionManager

自动检测管理器接口。

```python
class AutoDetectionManager:
    def __init__(self, zhuque_detector: ZhuqueDetector, logger):
        self.detector = zhuque_detector
        self.logger = logger
        self.enabled = True
        self.threshold = 0.2
        self.max_retries = 3

    def detect_chapter_async(self, chapter_content: str, chapter_num: int) -> Optional[DetectionResult]:
        """异步检测章节内容"""
        pass

    def should_regenerate(self, detection_result: Optional[DetectionResult]) -> bool:
        """判断是否需要重新生成"""
        pass

    def set_enabled(self, enabled: bool):
        """启用或禁用自动检测"""
        pass

    def set_threshold(self, threshold: Optional[float]):
        """设置 AI 生成概率阈值"""
        pass

    def set_max_retries(self, max_retries: int):
        """设置最大重试次数"""
        pass

    def append_detection_to_output(self, content: str, detection_result: Optional[DetectionResult],
                                   retry_count: int = 0) -> str:
        """将检测结果附加到输出内容"""
        pass
```

## 命令行接口

### 主要参数

| 参数 | 说明 | 必需 | 示例 |
|------|------|------|------|
| `--mode` | 生成模式 | 是 | `--mode continue` |
| `--prompt` | 提示词 | 是 | `--prompt "故事开头"` |
| `--output` | 输出文件 | 否 | `--output output.txt` |
| `--config` | 配置文件路径 | 否 | `--config config.yaml` |
| `--verbose` | 详细输出 | 否 | `--verbose` |

### 生成模式

| 模式 | 说明 | 专属参数 |
|------|------|----------|
| `continue` | 从开头续写 | 无 |
| `outline` | 生成大纲 | `--chapters` |
| `custom` | 定制化生成 | `--style`, `--characters`, `--background` |
| `serial` | 长篇连载 | `--chapter`, `--context-file`, `--skip-detect`, `--detect-threshold`, `--max-retry` |
| `world-building` | 世界观生成 | `--world-type` |
| `character` | 人物设定 | `--role` |
| `plot` | 剧情设定 | `--story-type` |
| `review` | 自动审稿 | `--input`, `--focus-areas` |
| `detect` | 朱雀 AI 检测 | `--input`, `--batch` |

### Serial 模式专属参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--chapter` | 章节编号 | 无 |
| `--context-file` | 上下文文件路径 | 无 |
| `--skip-detect` | 跳过自动检测 | False |
| `--detect-threshold` | AI 生成概率阈值 | 0.2 (20%) |
| `--max-retry` | 最大重试次数 | 3 |

## 配置文件

### 配置项

```yaml
api_key: "your-anthropic-api-key"
model: "claude-3-5-sonnet-20241022"
max_tokens: 2000
temperature: 0.7
context_window: 100000
zhuque_api_key: "your-zhuque-api-key"
zhuque_endpoint: "https://api.zhuque-ai.com"
```

### 环境变量

| 变量名 | 说明 |
|--------|------|
| `ANTHROPIC_API_KEY` | Anthropic API 密钥 |
| `ZHUQUE_API_KEY` | 朱雀 AI API 密钥 |

## 异常类型

| 异常类 | 说明 |
|--------|------|
| `NovelGenError` | 基础异常类 |
| `ConfigError` | 配置错误 |
| `APIError` | API 调用错误 |
| `APIRateLimitError` | API 速率限制错误 |
| `ContextError` | 上下文管理错误 |
| `FileError` | 文件操作错误 |
| `ZhuqueAPIError` | 朱雀 API 错误 |

---

**最后更新**: 2026-05-27