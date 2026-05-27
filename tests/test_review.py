"""测试审稿和检测模块"""

import json
from unittest.mock import Mock, patch

import pytest
import requests

from novel_gen.review import ReviewAnalyzer, ZhuqueDetector, AutoDetectionManager
from novel_gen.api_client import ClaudeAPIClient
from novel_gen.exceptions import ZhuqueAPIError
from novel_gen.models import DetectionResult, ReviewProblem, ReviewResult


class TestReviewProblem:
    """测试 ReviewProblem 数据模型"""

    def test_creation(self):
        """测试创建审稿问题对象"""
        problem = ReviewProblem(
            location="第1段",
            description="语法错误",
            suggestion="修改语法",
            severity="major"
        )
        assert problem.location == "第1段"
        assert problem.description == "语法错误"
        assert problem.suggestion == "修改语法"
        assert problem.severity == "major"


class TestReviewResult:
    """测试 ReviewResult 数据模型"""

    def test_creation(self):
        """测试创建审稿结果对象"""
        problems = [
            ReviewProblem(
                location="第1段",
                description="语法错误",
                suggestion="修改语法",
                severity="major"
            )
        ]
        result = ReviewResult(
            problems=problems,
            overall_score=85,
            severity_distribution={"critical": 0, "major": 1, "minor": 0}
        )
        assert len(result.problems) == 1
        assert result.overall_score == 85
        assert result.severity_distribution["major"] == 1


class TestReviewAnalyzer:
    """测试 ReviewAnalyzer 类"""

    def test_initialization(self):
        """测试初始化审稿分析器"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        analyzer = ReviewAnalyzer(mock_api_client)
        assert analyzer.api_client == mock_api_client

    def test_build_review_prompt(self):
        """测试构建审稿提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        analyzer = ReviewAnalyzer(mock_api_client)
        prompt = analyzer._build_review_prompt("测试文本", ["语法", "逻辑"])
        assert "测试文本" in prompt
        assert "语法, 逻辑" in prompt

    def test_build_review_prompt_without_focus_areas(self):
        """测试不指定重点检查区域时构建提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        analyzer = ReviewAnalyzer(mock_api_client)
        prompt = analyzer._build_review_prompt("测试文本", None)
        assert "测试文本" in prompt
        assert "重点检查方面" not in prompt

    def test_parse_review_response_with_valid_json(self):
        """测试解析有效的 JSON 响应"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        analyzer = ReviewAnalyzer(mock_api_client)

        response_text = """这是一个审稿结果
        {
          "problems": [
            {
              "location": "第1段",
              "description": "语法错误",
              "suggestion": "修改语法",
              "severity": "major"
            }
          ],
          "overall_score": 85
        }"""

        result = analyzer._parse_review_response(response_text)
        assert isinstance(result, ReviewResult)
        assert len(result.problems) == 1
        assert result.problems[0].location == "第1段"
        assert result.overall_score == 85
        assert result.severity_distribution["major"] == 1

    def test_parse_review_response_with_multiple_problems(self):
        """测试解析包含多个问题的响应"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        analyzer = ReviewAnalyzer(mock_api_client)

        response_data = {
            "problems": [
                {"location": "第1段", "description": "错误1", "suggestion": "建议1", "severity": "critical"},
                {"location": "第2段", "description": "错误2", "suggestion": "建议2", "severity": "major"},
                {"location": "第3段", "description": "错误3", "suggestion": "建议3", "severity": "minor"}
            ],
            "overall_score": 70
        }
        response_text = json.dumps(response_data)

        result = analyzer._parse_review_response(response_text)
        assert len(result.problems) == 3
        assert result.severity_distribution["critical"] == 1
        assert result.severity_distribution["major"] == 1
        assert result.severity_distribution["minor"] == 1

    def test_parse_review_response_without_json(self):
        """测试解析不包含 JSON 的响应"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        analyzer = ReviewAnalyzer(mock_api_client)
        response_text = "这是一个没有 JSON 的响应"

        result = analyzer._parse_review_response(response_text)
        assert len(result.problems) == 0
        assert result.overall_score == 100

    def test_parse_review_response_with_invalid_json(self):
        """测试解析无效的 JSON 响应"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        analyzer = ReviewAnalyzer(mock_api_client)
        response_text = "{ invalid json }"

        result = analyzer._parse_review_response(response_text)
        assert len(result.problems) == 0
        assert result.overall_score == 100

    @patch.object(ReviewAnalyzer, '_build_review_prompt')
    @patch.object(ReviewAnalyzer, '_parse_review_response')
    def test_analyze(self, mock_parse, mock_build_prompt):
        """测试分析文本"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_response = Mock()
        mock_response.text = "审稿结果"
        mock_api_client.generate.return_value = mock_response

        analyzer = ReviewAnalyzer(mock_api_client)
        mock_build_prompt.return_value = "提示词"
        mock_parse.return_value = ReviewResult(
            problems=[],
            overall_score=100,
            severity_distribution={"critical": 0, "major": 0, "minor": 0}
        )

        result = analyzer.analyze("测试文本", ["语法"])
        assert isinstance(result, ReviewResult)
        mock_api_client.generate.assert_called_once()


class TestZhuqueDetector:
    """测试 ZhuqueDetector 类"""

    def test_initialization(self):
        """测试初始化朱雀 AI 检测器"""
        detector = ZhuqueDetector(api_key="test-key")
        assert detector.api_key == "test-key"
        assert detector.endpoint == "https://api.zhuque.ai/detect"

    def test_initialization_with_custom_endpoint(self):
        """测试使用自定义端点初始化检测器"""
        detector = ZhuqueDetector(
            api_key="test-key",
            endpoint="https://custom.api.com/detect"
        )
        assert detector.endpoint == "https://custom.api.com/detect"

    @patch('requests.post')
    def test_detect_success(self, mock_post):
        """测试成功检测"""
        mock_response = Mock()
        mock_response.json.return_value = {
            'originality_score': 0.9,
            'ai_probability': 0.1,
            'similarity_analysis': '低相似度'
        }
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        detector = ZhuqueDetector(api_key="test-key")
        result = detector.detect("测试文本")

        assert isinstance(result, DetectionResult)
        assert result.originality_score == 0.9
        assert result.ai_probability == 0.1
        assert "低相似度" in result.similarity_analysis

    @patch('requests.post')
    def test_detect_api_error(self, mock_post):
        """测试 API 错误"""
        mock_post.side_effect = requests.exceptions.RequestException("API 错误")

        detector = ZhuqueDetector(api_key="test-key")
        with pytest.raises(ZhuqueAPIError) as exc_info:
            detector.detect("测试文本")
        assert "朱雀 AI 检测失败" in str(exc_info.value)

    @patch('requests.post')
    def test_call_zhuque_api(self, mock_post):
        """测试调用朱雀 AI API"""
        mock_response = Mock()
        mock_response.json.return_value = {
            'originality_score': 0.8,
            'ai_probability': 0.2,
            'similarity_analysis': '中等相似度'
        }
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response

        detector = ZhuqueDetector(api_key="test-key")
        result = detector._call_zhuque_api("测试文本")

        assert result['originality_score'] == 0.8
        mock_post.assert_called_once()
        assert 'Bearer test-key' in mock_post.call_args[1]['headers']['Authorization']

    def test_generate_report(self):
        """测试生成检测报告"""
        detector = ZhuqueDetector(api_key="test-key")
        response = {
            'originality_score': 0.85,
            'ai_probability': 0.15,
            'similarity_analysis': '低相似度'
        }
        report = detector._generate_report(response)

        assert "朱雀 AI 检测报告" in report
        assert "0.85" in report
        assert "15.00%" in report
        assert "低相似度" in report


class TestAutoDetectionManager:
    """测试 AutoDetectionManager 类"""

    def test_initialization(self):
        """测试初始化自动检测管理器"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        assert manager.detector == mock_detector
        assert manager.enabled is True
        assert manager.threshold == 0.2
        assert manager.max_retries == 3

    def test_initialization_with_custom_logger(self):
        """测试使用自定义日志记录器初始化"""
        import logging
        mock_detector = Mock()
        custom_logger = logging.getLogger("test")
        manager = AutoDetectionManager(mock_detector, custom_logger)
        assert manager.logger == custom_logger

    @patch.object(AutoDetectionManager, 'detect_chapter_async')
    def test_should_regenerate_with_none_result(self, mock_detect):
        """测试检测结果为 None 时不重试"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        assert manager.should_regenerate(None) is False

    def test_should_regenerate_below_threshold(self):
        """测试 AI 生成概率低于阈值时不重试"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        manager.set_threshold(0.5)
        result = DetectionResult(
            originality_score=0.9,
            ai_probability=0.3,
            similarity_analysis="低相似度",
            report="测试报告"
        )
        assert manager.should_regenerate(result) is False

    def test_should_regenerate_above_threshold(self):
        """测试 AI 生成概率高于阈值时重试"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        manager.set_threshold(0.2)
        result = DetectionResult(
            originality_score=0.6,
            ai_probability=0.8,
            similarity_analysis="高相似度",
            report="测试报告"
        )
        assert manager.should_regenerate(result) is True

    def test_set_enabled(self):
        """测试设置启用状态"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        manager.set_enabled(False)
        assert manager.enabled is False
        manager.set_enabled(True)
        assert manager.enabled is True

    def test_set_threshold(self):
        """测试设置阈值"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        manager.set_threshold(0.5)
        assert manager.threshold == 0.5

    def test_set_threshold_none(self):
        """测试设置阈值为 None 时使用默认值"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        manager.set_threshold(None)
        assert manager.threshold == 0.2

    def test_set_max_retries(self):
        """测试设置最大重试次数"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        manager.set_max_retries(5)
        assert manager.max_retries == 5

    def test_detect_chapter_async_disabled(self):
        """测试自动检测被禁用时返回 None"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        manager.set_enabled(False)
        result = manager.detect_chapter_async("测试内容", 1)
        assert result is None

    def test_detect_chapter_async_success(self):
        """测试成功检测章节"""
        mock_detector = Mock()
        expected_result = DetectionResult(
            originality_score=0.9,
            ai_probability=0.1,
            similarity_analysis="低相似度",
            report="测试报告"
        )
        mock_detector.detect.return_value = expected_result

        manager = AutoDetectionManager(mock_detector)
        result = manager.detect_chapter_async("测试内容", 1)

        assert result == expected_result
        mock_detector.detect.assert_called_once_with("测试内容")

    def test_detect_chapter_async_failure(self):
        """测试检测失败时返回 None"""
        mock_detector = Mock()
        mock_detector.detect.side_effect = ZhuqueAPIError("检测失败")
        manager = AutoDetectionManager(mock_detector)
        result = manager.detect_chapter_async("测试内容", 1)
        assert result is None

    def test_append_detection_to_output_with_none_result(self):
        """测试检测结果为 None 时不附加信息"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        content = "原始内容"
        result = manager.append_detection_to_output(content, None)
        assert result == content

    def test_append_detection_to_output_with_result(self):
        """测试附加检测结果到内容"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        detection_result = DetectionResult(
            originality_score=0.9,
            ai_probability=0.1,
            similarity_analysis="低相似度",
            report="完整报告"
        )
        content = "原始内容"
        result = manager.append_detection_to_output(content, detection_result)

        assert "原始内容" in result
        assert "朱雀 AI 检测报告" in result
        assert "0.9" in result  # originality_score
        assert "10.00%" in result  # ai_probability
        assert "低相似度" in result

    def test_append_detection_to_output_with_retry(self):
        """测试附加重试信息"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        detection_result = DetectionResult(
            originality_score=0.95,
            ai_probability=0.05,
            similarity_analysis="低相似度",
            report="完整报告"
        )
        content = "原始内容"
        result = manager.append_detection_to_output(content, detection_result, retry_count=2)

        assert "重试次数：2" in result
        assert "✓ 通过检测" in result

    def test_append_detection_to_output_with_retry_failed(self):
        """测试重试失败时的信息"""
        mock_detector = Mock()
        manager = AutoDetectionManager(mock_detector)
        manager.set_threshold(0.1)
        detection_result = DetectionResult(
            originality_score=0.8,
            ai_probability=0.3,
            similarity_analysis="高相似度",
            report="完整报告"
        )
        content = "原始内容"
        result = manager.append_detection_to_output(content, detection_result, retry_count=3)

        assert "重试次数：3" in result
        assert "✗ 未通过检测（达到重试上限）" in result