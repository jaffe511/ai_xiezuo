"""审稿和检测模块

包含自动审稿和 AI 检测功能
"""

import json
import logging
import re
from typing import Dict, List, Optional

import requests

from novel_gen.api_client import ClaudeAPIClient
from novel_gen.exceptions import ZhuqueAPIError
from novel_gen.models import DetectionResult, ReviewProblem, ReviewResult


class ReviewAnalyzer:
    """自动审稿分析器

    使用 Claude API 对文本进行审稿检查
    """

    def __init__(self, api_client: ClaudeAPIClient):
        """初始化审稿分析器

        Args:
            api_client: Claude API 客户端
        """
        self.api_client = api_client

    def analyze(self, text: str, focus_areas: Optional[List[str]] = None) -> ReviewResult:
        """分析文本并返回审稿结果

        Args:
            text: 待分析文本
            focus_areas: 重点检查方面列表（可选）

        Returns:
            审稿结果
        """
        prompt = self._build_review_prompt(text, focus_areas)
        response = self.api_client.generate(prompt, max_tokens=4000)
        return self._parse_review_response(response.text)

    def _build_review_prompt(self, text: str, focus_areas: Optional[List[str]] = None) -> str:
        """构建审稿提示词

        Args:
            text: 待分析文本
            focus_areas: 重点检查方面列表

        Returns:
            构建的提示词
        """
        prompt = "请对以下文本进行审稿检查，找出语法、逻辑、连贯性等方面的问题：\n\n"
        if focus_areas:
            prompt += f"重点检查方面：{', '.join(focus_areas)}\n\n"
        prompt += f"文本：\n{text}\n\n"
        prompt += """请以 JSON 格式返回审稿结果，包含以下字段：
{
  "problems": [
    {
      "location": "问题位置（段落/句子）",
      "description": "问题描述",
      "suggestion": "修改建议",
      "severity": "严重程度（critical/major/minor）"
    }
  ],
  "overall_score": 0-100 之间的评分
}
"""
        return prompt

    def _parse_review_response(self, response: str) -> ReviewResult:
        """解析审稿响应

        Args:
            response: Claude API 返回的响应文本

        Returns:
            审稿结果对象
        """
        try:
            # 尝试从响应中提取 JSON
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                data = json.loads(json_match.group())
            else:
                # 如果没有找到 JSON，使用空列表和默认评分
                data = {"problems": [], "overall_score": 100}

            problems = []
            severity_distribution = {"critical": 0, "major": 0, "minor": 0}

            for problem_data in data.get("problems", []):
                problem = ReviewProblem(
                    location=problem_data.get("location", "未知"),
                    description=problem_data.get("description", ""),
                    suggestion=problem_data.get("suggestion", ""),
                    severity=problem_data.get("severity", "minor")
                )
                problems.append(problem)

                # 统计严重程度分布
                severity = problem.severity.lower()
                if severity in severity_distribution:
                    severity_distribution[severity] += 1

            overall_score = data.get("overall_score", 100)

            return ReviewResult(
                problems=problems,
                overall_score=overall_score,
                severity_distribution=severity_distribution
            )
        except (json.JSONDecodeError, KeyError) as e:
            # 解析失败时返回空结果
            return ReviewResult(
                problems=[],
                overall_score=100,
                severity_distribution={"critical": 0, "major": 0, "minor": 0}
            )


class ZhuqueDetector:
    """朱雀 AI 检测器

    调用朱雀 AI API 检测文本的 AI 生成概率
    """

    def __init__(self, api_key: str, endpoint: str = "https://api.zhuque.ai/detect"):
        """初始化朱雀 AI 检测器

        Args:
            api_key: 朱雀 AI API 密钥
            endpoint: 朱雀 AI API 端点
        """
        self.api_key = api_key
        self.endpoint = endpoint

    def detect(self, text: str) -> DetectionResult:
        """调用朱雀 AI 检测文本

        Args:
            text: 待检测文本

        Returns:
            检测结果

        Raises:
            ZhuqueAPIError: 检测失败时抛出
        """
        try:
            response = self._call_zhuque_api(text)
            return DetectionResult(
                originality_score=response.get('originality_score', 0.0),
                ai_probability=response.get('ai_probability', 0.0),
                similarity_analysis=response.get('similarity_analysis', '无'),
                report=self._generate_report(response)
            )
        except Exception as e:
            raise ZhuqueAPIError(f"朱雀 AI 检测失败: {str(e)}")

    def _call_zhuque_api(self, text: str) -> Dict:
        """调用朱雀 AI API

        Args:
            text: 待检测文本

        Returns:
            API 响应数据

        Raises:
            ZhuqueAPIError: API 调用失败时抛出
        """
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }

        payload = {
            'text': text,
            'language': 'zh-CN'
        }

        try:
            response = requests.post(self.endpoint, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise ZhuqueAPIError(f"朱雀 AI API 调用失败: {str(e)}")

    def _generate_report(self, response: Dict) -> str:
        """生成检测报告

        Args:
            response: API 响应数据

        Returns:
            检测报告文本
        """
        report = "朱雀 AI 检测报告\n"
        report += f"原创性评分：{response.get('originality_score', 0.0)}\n"
        report += f"AI 生成概率：{response.get('ai_probability', 0.0):.2%}\n"
        report += f"相似度分析：{response.get('similarity_analysis', '无')}\n"
        return report


class AutoDetectionManager:
    """自动检测管理器

    管理长篇连载模式下的自动检测流程
    """

    def __init__(self, zhuque_detector: ZhuqueDetector, logger: Optional[logging.Logger] = None):
        """初始化自动检测管理器

        Args:
            zhuque_detector: 朱雀 AI 检测器
            logger: 日志记录器
        """
        self.detector = zhuque_detector
        self.logger = logger or logging.getLogger(__name__)
        self.enabled = True
        self.threshold = 0.2  # 默认阈值 20%
        self.max_retries = 3  # 默认最大重试次数

    def detect_chapter_async(self, chapter_content: str, chapter_num: int) -> Optional[DetectionResult]:
        """异步检测章节内容

        Args:
            chapter_content: 章节内容
            chapter_num: 章节编号

        Returns:
            检测结果，如果检测失败或被禁用则返回 None
        """
        if not self.enabled:
            return None

        try:
            self.logger.info(f"开始检测第 {chapter_num} 章...")
            result = self.detector.detect(chapter_content)
            self.logger.info(f"第 {chapter_num} 章检测完成，AI 生成概率: {result.ai_probability:.2%}")
            return result
        except ZhuqueAPIError as e:
            self.logger.warning(f"第 {chapter_num} 章检测失败: {str(e)}")
            return None
        except Exception as e:
            self.logger.error(f"第 {chapter_num} 章检测过程中发生意外错误: {str(e)}")
            return None

    def should_regenerate(self, detection_result: Optional[DetectionResult]) -> bool:
        """判断是否需要重新生成

        Args:
            detection_result: 检测结果

        Returns:
            如果 AI 生成概率超过阈值则返回 True
        """
        if detection_result is None:
            return False
        return detection_result.ai_probability > self.threshold

    def set_enabled(self, enabled: bool):
        """启用或禁用自动检测

        Args:
            enabled: 是否启用自动检测
        """
        self.enabled = enabled

    def set_threshold(self, threshold: Optional[float]):
        """设置 AI 生成概率阈值

        Args:
            threshold: 阈值，如果为 None 则使用默认值 0.2
        """
        self.threshold = threshold if threshold is not None else 0.2

    def set_max_retries(self, max_retries: int):
        """设置最大重试次数

        Args:
            max_retries: 最大重试次数
        """
        self.max_retries = max_retries

    def append_detection_to_output(self, content: str, detection_result: Optional[DetectionResult],
                                   retry_count: int = 0) -> str:
        """将检测结果附加到输出内容

        Args:
            content: 原始内容
            detection_result: 检测结果
            retry_count: 重试次数

        Returns:
            附加检测信息后的内容
        """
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