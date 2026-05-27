"""
数据模型定义
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional


@dataclass
class DetectionResult:
    """朱雀 AI 检测结果数据模型"""

    originality_score: float
    ai_probability: float
    similarity_analysis: str
    report: str


@dataclass
class ReviewProblem:
    """审稿问题数据模型"""

    location: str
    description: str
    suggestion: str
    severity: str


@dataclass
class ReviewResult:
    """审稿结果数据模型"""

    problems: List[ReviewProblem]
    overall_score: float
    severity_distribution: Dict[str, int]


@dataclass
class Chapter:
    """章节数据模型"""

    number: int
    content: str
    tokens: int


@dataclass
class Context:
    """上下文数据模型"""

    summaries: List[str] = field(default_factory=list)
    history: List[Chapter] = field(default_factory=list)


@dataclass
class ClaudeResponse:
    """Claude API 响应数据模型"""

    text: str
    usage: Dict


@dataclass
class GenerationResult:
    """生成结果数据模型"""

    content: str
    mode: str
    chapter: Optional[int] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    usage: Optional[Dict] = None
    detection_result: Optional[DetectionResult] = None