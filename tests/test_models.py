"""
数据模型单元测试
"""

import pytest
from novel_gen.models import (
    DetectionResult,
    Chapter,
    Context,
    ClaudeResponse,
    GenerationResult,
)


class TestDetectionResult:
    """测试 DetectionResult 数据模型"""

    def test_creation(self):
        """测试创建 DetectionResult"""
        result = DetectionResult(
            originality_score=0.85,
            ai_probability=0.15,
            similarity_analysis="低相似度",
            report="详细报告..."
        )
        assert result.originality_score == 0.85
        assert result.ai_probability == 0.15
        assert result.similarity_analysis == "低相似度"
        assert result.report == "详细报告..."


class TestChapter:
    """测试 Chapter 数据模型"""

    def test_creation(self):
        """测试创建 Chapter"""
        chapter = Chapter(number=1, content="章节内容", tokens=500)
        assert chapter.number == 1
        assert chapter.content == "章节内容"
        assert chapter.tokens == 500


class TestContext:
    """测试 Context 数据模型"""

    def test_default_values(self):
        """测试默认值"""
        context = Context()
        assert context.summaries == []
        assert context.history == []

    def test_custom_values(self):
        """测试自定义值"""
        chapter1 = Chapter(number=1, content="第一章", tokens=500)
        chapter2 = Chapter(number=2, content="第二章", tokens=600)
        context = Context(
            summaries=["摘要1", "摘要2"], history=[chapter1, chapter2]
        )
        assert len(context.summaries) == 2
        assert len(context.history) == 2
        assert context.summaries[0] == "摘要1"
        assert context.history[0].number == 1


class TestClaudeResponse:
    """测试 ClaudeResponse 数据模型"""

    def test_creation(self):
        """测试创建 ClaudeResponse"""
        usage = {"input_tokens": 100, "output_tokens": 200}
        response = ClaudeResponse(text="生成内容", usage=usage)
        assert response.text == "生成内容"
        assert response.usage == usage


class TestGenerationResult:
    """测试 GenerationResult 数据模型"""

    def test_basic_creation(self):
        """测试基本创建"""
        result = GenerationResult(content="生成内容", mode="continue")
        assert result.content == "生成内容"
        assert result.mode == "continue"
        assert result.chapter is None
        assert result.timestamp is not None  # timestamp 应该自动生成

    def test_with_chapter(self):
        """测试带章节编号"""
        result = GenerationResult(content="章节内容", mode="serial", chapter=1)
        assert result.chapter == 1

    def test_with_usage(self):
        """测试带使用信息"""
        usage = {"input_tokens": 100, "output_tokens": 200}
        result = GenerationResult(content="生成内容", mode="continue", usage=usage)
        assert result.usage == usage

    def test_with_detection_result(self):
        """测试带检测结果"""
        detection = DetectionResult(
            originality_score=0.85,
            ai_probability=0.15,
            similarity_analysis="低相似度",
            report="详细报告...",
        )
        result = GenerationResult(
            content="章节内容", mode="serial", chapter=1, detection_result=detection
        )
        assert result.detection_result is not None
        assert result.detection_result.ai_probability == 0.15

    def test_timestamp_format(self):
        """测试时间戳格式"""
        result = GenerationResult(content="生成内容", mode="continue")
        assert isinstance(result.timestamp, str)
        # ISO 格式应该包含 'T'
        assert "T" in result.timestamp

    def test_all_fields(self):
        """测试所有字段"""
        usage = {"input_tokens": 100, "output_tokens": 200}
        detection = DetectionResult(
            originality_score=0.85,
            ai_probability=0.15,
            similarity_analysis="低相似度",
            report="详细报告...",
        )
        result = GenerationResult(
            content="完整内容",
            mode="serial",
            chapter=1,
            usage=usage,
            detection_result=detection,
        )
        assert result.content == "完整内容"
        assert result.mode == "serial"
        assert result.chapter == 1
        assert result.usage == usage
        assert result.detection_result == detection