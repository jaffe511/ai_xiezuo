# AI Novel Generator - Technical Design

Feature Name: ai-novel-generator
Updated: 2026-05-27

## Description

AI Novel Generator 是一个基于 Anthropic Claude API 的命令行工具，用于辅助小说创作。该工具支持多种生成模式（续写、大纲、定制化、长篇连载、世界观生成、人物设定、剧情设定），并提供自动审稿和朱雀 AI 检测功能。系统通过自动摘要策略管理长文本上下文，确保生成内容的连贯性和质量。

系统采用模块化架构，将命令行接口、LLM 交互、上下文管理、文件 I/O、文本分析等功能分离，便于维护和扩展。

## Architecture

```mermaid
graph TD
    A[CLI Entry Point] --> B[Command Parser]
    B --> C{Generation Mode}
    C -->|Continue| D[Continue Generator]
    C -->|Outline| E[Outline Generator]
    C -->|Custom| F[Custom Generator]
    C -->|Serial| G[Serial Generator]
    C -->|World Building| H1[World Generator]
    C -->|Character| H2[Character Generator]
    C -->|Plot| H3[Plot Generator]
    C -->|Review| H4[Review Analyzer]
    C -->|Detect| H5[Zhuque Detector]
    D --> I[Context Manager]
    E --> I
    F --> I
    G --> I
    I --> J[Claude API Client]
    J --> K[Response Processor]
    K --> L[Output Formatter]
    L --> M[File Writer]
    I --> N[Summary Generator]
    N --> I
    H4 --> J
    H5 --> P[Zhuque API Client]
    O[Config Manager] --> I
    O --> J
    O --> P
    Q[Logger] --> A
    Q --> J
    Q --> K
    Q --> M
    Q --> P

    subgraph "Core Components"
        I
        J
        K
    end

    subgraph "Generators"
        D
        E
        F
        G
        H1
        H2
        H3
    end

    subgraph "Analyzers"
        H4
        H5
    end

    subgraph "Utilities"
        O
        Q
    end
```

### Architecture Overview

系统采用分层架构，主要包含以下层次：

1. **CLI Layer**: 命令行接口层，负责参数解析和用户交互
2. **Generator Layer**: 生成器层，包含不同模式的生成逻辑
3. **Context Layer**: 上下文管理层，处理历史信息和摘要
4. **API Layer**: API 交互层，与 Claude API 通信
5. **Utility Layer**: 工具层，提供配置、日志等功能

数据流从 CLI 开始，经过相应的生成器，通过 Context Manager 管理，最后通过 Claude API 生成内容并输出。

## Components and Interfaces

### 1. CLI Entry Point

**Description**: 主程序入口，解析命令行参数并路由到相应的生成器

**Interface**:
```python
def main():
    """主程序入口"""
    parser = create_argument_parser()
    args = parser.parse_args()
    logger = setup_logger(args.verbose)
    config = load_config()

    try:
        generator = create_generator(args.mode, config)
        result = generator.generate(args)
        output_result(result, args)
    except Exception as e:
        handle_error(e, logger)
        sys.exit(1)
```

**Dependencies**: argparse, logging, Config Manager, Generator Factory

### 2. Command Parser

**Description**: 解析命令行参数，验证参数合法性

**Interface**:
```python
def create_argument_parser() -> ArgumentParser:
    """创建参数解析器"""
    parser = ArgumentParser(description='AI Novel Generator')
    parser.add_argument('--mode', choices=['continue', 'outline', 'custom', 'serial'])
    parser.add_argument('--prompt', type=str)
    parser.add_argument('--output', type=str)
    parser.add_argument('--config', type=str)
    parser.add_argument('--verbose', action='store_true')
    return parser
```

**Dependencies**: argparse

### 3. Generator Base Class

**Description**: 所有生成器的基类，定义通用接口

**Interface**:
```python
class Generator(ABC):
    @abstractmethod
    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成内容的核心方法"""
        pass

    @abstractmethod
    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建发送给 Claude 的提示词"""
        pass
```

**Dependencies**: abc

### 4. Continue Generator

**Description**: 实现从开头续写模式

**Interface**:
```python
class ContinueGenerator(Generator):
    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        return f"请续写以下故事开头，保持风格和语调一致：\n\n{args.prompt}"

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=2000)
        return GenerationResult(content=response.text, mode='continue')
```

**Dependencies**: Generator, Claude API Client

### 5. Outline Generator

**Description**: 实现大纲生成模式

**Interface**:
```python
class OutlineGenerator(Generator):
    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        chapters = getattr(args, 'chapters', 10)
        return f"请根据以下主题生成包含 {chapters} 章的故事大纲：\n\n{args.prompt}"

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='outline')
```

**Dependencies**: Generator, Claude API Client

### 6. Custom Generator

**Description**: 实现定制化生成模式

**Interface**:
```python
class CustomGenerator(Generator):
    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        style = getattr(args, 'style', '现代小说')
        characters = getattr(args, 'characters', '')
        background = getattr(args, 'background', '')

        prompt = f"风格：{style}\n"
        if characters:
            prompt += f"角色：{characters}\n"
        if background:
            prompt += f"背景：{background}\n"
        prompt += f"\n请根据以上设定生成故事：\n\n{args.prompt}"

        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=2000)
        return GenerationResult(content=response.text, mode='custom')
```

**Dependencies**: Generator, Claude API Client

### 7. Serial Generator

**Description**: 实现长篇连载模式

**Interface**:
```python
class SerialGenerator(Generator):
    def __init__(self, api_client: ClaudeAPIClient, context_manager: ContextManager,
                 auto_detection_manager: Optional[AutoDetectionManager] = None):
        super().__init__(api_client)
        self.context_manager = context_manager
        self.auto_detection_manager = auto_detection_manager

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        previous_content = self.context_manager.get_context()
        chapter_num = getattr(args, 'chapter', 1)

        prompt = f"以下是故事的现有内容（到第 {chapter_num - 1} 章）：\n\n{previous_content}\n\n"
        prompt += f"请创作第 {chapter_num} 章："

        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        context = self.context_manager.load_context(args.context_file)

        # 配置自动检测
        if self.auto_detection_manager is not None:
            skip_detect = getattr(args, 'skip_detect', False)
            detect_threshold = getattr(args, 'detect_threshold', None)
            max_retry = getattr(args, 'max_retry', None)

            if skip_detect:
                self.auto_detection_manager.set_enabled(False)
            if detect_threshold is not None:
                self.auto_detection_manager.set_threshold(detect_threshold)
            if max_retry is not None:
                self.auto_detection_manager.set_max_retries(max_retry)

        # 生成章节，支持重试
        max_retries = self.auto_detection_manager.max_retries if self.auto_detection_manager else 0
        retry_count = 0
        chapter_content = ""
        detection_result = None

        while retry_count <= max_retries:
            # 构建提示词并生成
            prompt = self.build_prompt(args, context)
            response = self.api_client.generate(prompt, max_tokens=4000)

            # 记录生成信息
            if retry_count > 0:
                self.logger.info(f"第 {args.chapter} 章第 {retry_count + 1} 次生成完成")

            # 执行自动检测
            if self.auto_detection_manager and self.auto_detection_manager.enabled:
                detection_result = self.auto_detection_manager.detect_chapter_async(
                    response.text, args.chapter
                )

                # 判断是否需要重试
                if self.auto_detection_manager.should_regenerate(detection_result):
                    if retry_count < max_retries:
                        self.logger.warning(
                            f"第 {args.chapter} 章的 AI 生成概率 ({detection_result.ai_probability:.2%}) "
                            f"超过阈值 ({self.auto_detection_manager.threshold:.2%})，将重新生成..."
                        )
                        retry_count += 1
                        continue
                    else:
                        self.logger.warning(
                            f"第 {args.chapter} 章达到最大重试次数 ({max_retries})，"
                            f"使用最后一次生成的内容"
                        )

            # 生成成功或达到重试上限，保存内容
            chapter_content = response.text
            break

        # 更新上下文
        self.context_manager.add_content(chapter_content)
        self.context_manager.summarize_if_needed()

        # 将检测结果附加到输出
        if detection_result is not None:
            chapter_content = self.auto_detection_manager.append_detection_to_output(
                chapter_content, detection_result, retry_count
            )

        return GenerationResult(
            content=chapter_content,
            mode='serial',
            chapter=args.chapter,
            detection_result=detection_result
        )
```

**Dependencies**: Generator, Claude API Client, Context Manager, AutoDetectionManager

### 8. World Building Generator

**Description**: 实现世界观生成模式

**Interface**:
```python
class WorldBuildingGenerator(Generator):
    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        world_type = getattr(args, 'world_type', '通用')
        prompt = f"请为以下主题生成完整的世界观设定，世界观类型：{world_type}\n\n"
        prompt += f"主题：{args.prompt}\n\n"
        prompt += "世界观应包含：时代背景、地理环境、社会制度、魔法/科技系统、种族/势力等要素"
        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='world-building')
```

**Dependencies**: Generator, Claude API Client

### 9. Character Generator

**Description**: 实现人物设定生成模式

**Interface**:
```python
class CharacterGenerator(Generator):
    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        role = getattr(args, 'role', '角色')
        prompt = f"请为以下角色生成详细的人物设定，角色定位：{role}\n\n"
        prompt += f"角色名称或描述：{args.prompt}\n\n"
        prompt += "人物设定应包含：外貌特征、性格特点、背景故事、能力/技能、角色关系等信息"
        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=2000)
        return GenerationResult(content=response.text, mode='character')
```

**Dependencies**: Generator, Claude API Client

### 10. Plot Generator

**Description**: 实现剧情设定生成模式

**Interface**:
```python
class PlotGenerator(Generator):
    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        story_type = getattr(args, 'story_type', '通用')
        prompt = f"请为以下故事构思生成详细的剧情设定，故事类型：{story_type}\n\n"
        prompt += f"故事构思：{args.prompt}\n\n"
        prompt += "剧情设定应包含：主要冲突、情节转折点、角色发展弧线、故事结局等要素"
        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='plot')
```

**Dependencies**: Generator, Claude API Client

### 11. Review Analyzer

**Description**: 实现自动审稿功能

**Interface**:
```python
class ReviewAnalyzer:
    def __init__(self, api_client: ClaudeAPIClient):
        self.api_client = api_client

    def analyze(self, text: str, focus_areas: Optional[List[str]] = None) -> ReviewResult:
        """分析文本并返回审稿结果"""
        prompt = self._build_review_prompt(text, focus_areas)
        response = self.api_client.generate(prompt, max_tokens=4000)
        return self._parse_review_response(response.text)

    def _build_review_prompt(self, text: str, focus_areas: Optional[List[str]] = None) -> str:
        """构建审稿提示词"""
        prompt = "请对以下文本进行审稿检查，找出语法、逻辑、连贯性等方面的问题：\n\n"
        if focus_areas:
            prompt += f"重点检查方面：{', '.join(focus_areas)}\n\n"
        prompt += f"文本：\n{text}\n\n"
        prompt += "请以结构化格式返回问题列表，包括问题位置、问题描述、修改建议"
        return prompt

    def _parse_review_response(self, response: str) -> ReviewResult:
        """解析审稿响应"""
        # 实现解析逻辑，将响应转换为 ReviewResult 对象
        pass
```

**Dependencies**: Claude API Client

### 12. Zhuque AI Detector

**Description**: 实现朱雀 AI 检测功能

**Interface**:
```python
class ZhuqueDetector:
    def __init__(self, api_key: str, endpoint: str):
        self.api_key = api_key
        self.endpoint = endpoint

    def detect(self, text: str) -> DetectionResult:
        """调用朱雀 AI 检测文本"""
        try:
            response = self._call_zhuque_api(text)
            return DetectionResult(
                originality_score=response['originality_score'],
                ai_probability=response['ai_probability'],
                similarity_analysis=response['similarity_analysis'],
                report=self._generate_report(response)
            )
        except Exception as e:
            raise ZhuqueAPIError(f"朱雀 AI 检测失败: {str(e)}")

    def _call_zhuque_api(self, text: str) -> Dict:
        """调用朱雀 AI API"""
        # 实现具体的 API 调用逻辑
        pass

    def _generate_report(self, response: Dict) -> str:
        """生成检测报告"""
        report = "朱雀 AI 检测报告\n"
        report += f"原创性评分：{response['originality_score']}\n"
        report += f"AI 生成概率：{response['ai_probability']}\n"
        report += f"相似度分析：{response['similarity_analysis']}\n"
        return report
```

**Dependencies**: requests, 朱雀 AI API

### 13. Auto Detection Manager

**Description**: 管理长篇连载模式下的自动检测流程

**Interface**:
```python
class AutoDetectionManager:
    def __init__(self, zhuque_detector: ZhuqueDetector, logger):
        self.detector = zhuque_detector
        self.logger = logger
        self.enabled = True
        self.threshold = 0.2  # 默认阈值 20%
        self.max_retries = 3  # 默认最大重试次数

    def detect_chapter_async(self, chapter_content: str, chapter_num: int) -> Optional[DetectionResult]:
        """异步检测章节内容"""
        if not self.enabled:
            return None

        try:
            self.logger.info(f"开始检测第 {chapter_num} 章...")
            result = self.detector.detect(chapter_content)
            self.logger.info(f"第 {chapter_num} 章检测完成，AI 生成概率: {result.ai_probability}")

            return result
        except ZhuqueAPIError as e:
            self.logger.warning(f"第 {chapter_num} 章检测失败: {str(e)}")
            return None
        except Exception as e:
            self.logger.error(f"第 {chapter_num} 章检测过程中发生意外错误: {str(e)}")
            return None

    def should_regenerate(self, detection_result: Optional[DetectionResult]) -> bool:
        """判断是否需要重新生成"""
        if detection_result is None:
            return False
        return detection_result.ai_probability > self.threshold

    def set_enabled(self, enabled: bool):
        """启用或禁用自动检测"""
        self.enabled = enabled

    def set_threshold(self, threshold: Optional[float]):
        """设置 AI 生成概率阈值"""
        self.threshold = threshold if threshold is not None else 0.2

    def set_max_retries(self, max_retries: int):
        """设置最大重试次数"""
        self.max_retries = max_retries

    def append_detection_to_output(self, content: str, detection_result: Optional[DetectionResult],
                                   retry_count: int = 0) -> str:
        """将检测结果附加到输出内容"""
        if detection_result is None:
            return content

        detection_section = "\n\n" + "=" * 50 + "\n"
        detection_section += "朱雀 AI 检测报告\n"
        detection_section += "=" * 50 + "\n"
        detection_section += f"原创性评分：{detection_result.originality_score}\n"
        detection_section += f"AI 生成概率：{detection_result.ai_probability:.2%}\n"
        detection_section += f"相似度分析：{detection_result.similarity_analysis}\n"

        if retry_count > 0:
            detection_section += f"重试次数：{retry_count}\n"
            if detection_result.ai_probability <= self.threshold:
                detection_section += "状态：✓ 通过检测\n"
            else:
                detection_section += "状态：✗ 未通过检测（达到重试上限）\n"

        detection_section += "\n完整报告：\n" + detection_result.report

        return content + detection_section
```

**Dependencies**: ZhuqueDetector, Logger

### 14. Context Manager

**Description**: 管理生成上下文，包括历史内容和自动摘要

**Interface**:
```python
class ContextManager:
    def __init__(self, max_tokens: int = 100000):
        self.max_tokens = max_tokens
        self.history: List[Chapter] = []
        self.summaries: List[str] = []

    def add_content(self, content: str, chapter_num: int):
        """添加新章节内容"""
        chapter = Chapter(number=chapter_num, content=content, tokens=self._count_tokens(content))
        self.history.append(chapter)

    def get_context(self) -> str:
        """获取当前上下文"""
        context = ""
        for summary in self.summaries:
            context += f"[摘要] {summary}\n\n"
        for chapter in self.history[-3:]:  # 保留最近3章完整内容
            context += f"第{chapter.number}章\n{chapter.content}\n\n"
        return context

    def summarize_if_needed(self):
        """如果上下文接近限制，进行摘要"""
        if self._total_tokens() > self.max_tokens * 0.8:
            self._summarize_early_chapters()

    def _summarize_early_chapters(self):
        """对早期章节进行摘要"""
        if len(self.history) <= 3:
            return

        early_chapters = self.history[:-3]
        content_to_summarize = "\n\n".join([c.content for c in early_chapters])
        summary = self.summary_generator.summarize(content_to_summarize)
        self.summaries.append(summary)
        self.history = self.history[-3:]

    def save_to_file(self, filepath: str):
        """保存上下文到文件"""
        data = {
            'summaries': self.summaries,
            'history': [{'number': c.number, 'content': c.content} for c in self.history]
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_from_file(self, filepath: str):
        """从文件加载上下文"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.summaries = data['summaries']
            self.history = [Chapter(**c) for c in data['history']]
```

**Dependencies**: json, Claude API Client (for summarization)

### 9. Claude API Client

**Description**: 与 Anthropic Claude API 交互的客户端

**Interface**:
```python
class ClaudeAPIClient:
    def __init__(self, api_key: str, model: str = 'claude-3-5-sonnet-20241022'):
        self.api_key = api_key
        self.model = model
        self.client = anthropic.Anthropic(api_key=api_key)

    def generate(self, prompt: str, max_tokens: int = 2000, temperature: float = 0.7) -> ClaudeResponse:
        """生成内容"""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            return ClaudeResponse(text=message.content[0].text, usage=message.usage)
        except anthropic.RateLimitError as e:
            raise APIRateLimitError(str(e))
        except anthropic.APIError as e:
            raise APIError(f"Claude API error: {str(e)}")
```

**Dependencies**: anthropic

### 10. Config Manager

**Description**: 管理配置文件和环境变量

**Interface**:
```python
class ConfigManager:
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or self._get_default_config_path()
        self.config = self._load_config()

    def _get_default_config_path(self) -> str:
        """获取默认配置文件路径"""
        home = os.path.expanduser('~')
        return os.path.join(home, '.novel-gen', 'config.yaml')

    def _load_config(self) -> Dict:
        """加载配置"""
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        return self._get_default_config()

    def _get_default_config(self) -> Dict:
        """获取默认配置"""
        return {
            'api_key': os.getenv('ANTHROPIC_API_KEY', ''),
            'model': 'claude-3-5-sonnet-20241022',
            'max_tokens': 2000,
            'temperature': 0.7,
            'context_window': 100000
        }

    def get(self, key: str, default=None):
        """获取配置项"""
        return self.config.get(key, default)
```

**Dependencies**: yaml, os

### 11. Output Formatter

**Description**: 格式化输出内容

**Interface**:
```python
class OutputFormatter:
    @staticmethod
    def format(result: GenerationResult, format_type: str = 'txt') -> str:
        """格式化结果"""
        if format_type == 'txt':
            return result.content
        elif format_type == 'json':
            return json.dumps({
                'mode': result.mode,
                'content': result.content,
                'chapter': getattr(result, 'chapter', None),
                'timestamp': result.timestamp
            }, ensure_ascii=False, indent=2)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
```

**Dependencies**: json

### 12. File Writer

**Description**: 将内容写入文件

**Interface**:
```python
class FileWriter:
    @staticmethod
    def write(content: str, filepath: str, mode: str = 'w', append: bool = False):
        """写入文件"""
        write_mode = 'a' if append else 'w'
        with open(filepath, write_mode, encoding='utf-8') as f:
            f.write(content)

    @staticmethod
    def check_overwrite(filepath: str) -> bool:
        """检查是否覆盖"""
        if os.path.exists(filepath):
            response = input(f"文件 {filepath} 已存在，是否覆盖？(y/n): ")
            return response.lower() == 'y'
        return True
```

**Dependencies**: os

## Data Models

### GenerationResult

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

### DetectionResult

```python
@dataclass
class DetectionResult:
    originality_score: float
    ai_probability: float
    similarity_analysis: str
    report: str
```

### Context

```python
@dataclass
class Context:
    summaries: List[str] = field(default_factory=list)
    history: List[Chapter] = field(default_factory=list)
```

### Chapter

```python
@dataclass
class Chapter:
    number: int
    content: str
    tokens: int
```

### ClaudeResponse

```python
@dataclass
class ClaudeResponse:
    text: str
    usage: Dict
```

## Correctness Properties

### 1. 上下文一致性
- **Invariant**: 在长篇连载模式下，生成新章节时必须包含历史上下文信息
- **Verification**: ContextManager.get_context() 必须返回非空的历史摘要和最近章节

### 2. Token 限制遵守
- **Invariant**: 上下文总 token 数不得超过 Claude 模型的限制
- **Verification**: ContextManager._total_tokens() 返回值必须小于等于 max_tokens

### 3. 摘要完整性
- **Invariant**: 被摘要的章节的关键信息必须保留在摘要中
- **Verification**: 对比原始章节和摘要，验证角色、情节转折等关键信息存在

### 4. 配置验证
- **Invariant**: 配置文件中的 API 密钥必须非空且有效
- **Verification**: ConfigManager 加载配置后验证 api_key 字段

### 5. 文件编码一致性
- **Invariant**: 所有输出的文本文件必须使用 UTF-8 编码
- **Verification**: FileWriter 写入文件时指定 encoding='utf-8'

### 6. 错误传播
- **Invariant**: API 错误必须向上传播并提供有意义的错误信息
- **Verification**: ClaudeAPIClient 捕获异常并转换为自定义异常类型

## Error Handling

### Error Types

```python
class NovelGenError(Exception):
    """基础异常类"""
    pass

class ConfigError(NovelGenError):
    """配置错误"""
    pass

class APIError(NovelGenError):
    """API 调用错误"""
    pass

class APIRateLimitError(APIError):
    """API 速率限制错误"""
    pass

class ContextError(NovelGenError):
    """上下文管理错误"""
    pass

class FileError(NovelGenError):
    """文件操作错误"""
    pass
```

### Error Handling Strategies

1. **API Rate Limiting**
   - 重试策略：指数退避，最多重试 3 次
   - 用户提示：达到重试上限后提示用户稍后重试

2. **配置缺失**
   - 检查 API 密钥是否存在
   - 提供配置文件模板
   - 引导用户设置环境变量

3. **文件操作失败**
   - 检查文件权限
   - 提供覆盖确认
   - 记录详细错误日志

4. **上下文超限**
   - 自动触发摘要
   - 警告用户上下文已压缩
   - 提供选项调整摘要策略

5. **网络问题**
   - 超时设置：30 秒
   - 检查网络连接
   - 提供离线模式提示

## Test Strategy

### Unit Testing

1. **CLI Parser Test**
   - 测试参数解析正确性
   - 测试参数验证逻辑
   - 测试错误参数处理

2. **Generator Tests**
   - 测试每种生成模式的提示词构建
   - 测试生成器正确调用 API
   - 测试结果格式化

3. **Context Manager Tests**
   - 测试内容添加和获取
   - 测试自动摘要触发条件
   - 测试摘要质量（人工验证）
   - 测试上下文文件读写

4. **Config Manager Tests**
   - 测试配置文件加载
   - 测试默认配置
   - 测试环境变量优先级

5. **API Client Tests**
   - 测试正常调用
   - 测试错误处理
   - 测试重试逻辑（Mock）

### Integration Testing

1. **End-to-End Flow**
   - 测试完整的工作流：CLI → Generator → API → Output
   - 测试不同模式的功能
   - 测试文件输出

2. **Context Integration**
   - 测试长篇连载的上下文管理
   - 测试自动摘要功能

3. **Error Recovery**
   - 测试 API 失败后的恢复
   - 测试配置错误处理

### Performance Testing

1. **Token 计算**
   - 验证 token 计算准确性
   - 测试大文本的处理速度

2. **摘要生成**
   - 测试摘要生成时间
   - 评估摘要质量

### Manual Testing

1. **创意质量验证**
   - 人工评估生成内容的质量
   - 检查风格一致性
   - 验证情节连贯性

2. **用户体验测试**
   - 测试命令行易用性
   - 测试错误信息的清晰度

## References

[^1]: (Website) - Anthropic Claude API Documentation - https://docs.anthropic.com/
[^2]: (Website) - argparse module documentation - https://docs.python.org/3/library/argparse.html
[^3]: (Website) - YAML configuration format - https://yaml.org/spec/1.2/spec.html
[^4]: (Website) - UTF-8 encoding standard - https://en.wikipedia.org/wiki/UTF-8