"""测试数据模型模块（补充）"""

from novel_gen.models import ReviewProblem, ReviewResult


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

    def test_creation_with_multiple_problems(self):
        """测试创建包含多个问题的审稿结果"""
        problems = [
            ReviewProblem(
                location="第1段",
                description="错误1",
                suggestion="建议1",
                severity="critical"
            ),
            ReviewProblem(
                location="第2段",
                description="错误2",
                suggestion="建议2",
                severity="minor"
            )
        ]
        result = ReviewResult(
            problems=problems,
            overall_score=70,
            severity_distribution={"critical": 1, "major": 0, "minor": 1}
        )
        assert len(result.problems) == 2
        assert result.overall_score == 70
        assert result.severity_distribution["critical"] == 1
        assert result.severity_distribution["minor"] == 1

    def test_creation_empty_problems(self):
        """测试创建空问题的审稿结果"""
        result = ReviewResult(
            problems=[],
            overall_score=100,
            severity_distribution={"critical": 0, "major": 0, "minor": 0}
        )
        assert len(result.problems) == 0
        assert result.overall_score == 100
        assert all(count == 0 for count in result.severity_distribution.values())