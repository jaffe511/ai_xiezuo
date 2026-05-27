"""测试上下文管理器模块"""

import json
import tempfile
from unittest.mock import Mock, patch

import pytest

from novel_gen.context import ContextManager
from novel_gen.api_client import ClaudeAPIClient
from novel_gen.exceptions import ContextError


class TestContextManager:
    """测试 ContextManager 类"""

    def test_creation_with_default_parameters(self):
        """测试使用默认参数创建上下文管理器"""
        manager = ContextManager()
        assert manager.max_tokens == 100000
        assert manager.history == []
        assert manager.summaries == []
        assert manager.api_client is None

    def test_creation_with_custom_parameters(self):
        """测试使用自定义参数创建上下文管理器"""
        api_client = Mock(spec=ClaudeAPIClient)
        manager = ContextManager(max_tokens=50000, api_client=api_client)
        assert manager.max_tokens == 50000
        assert manager.api_client == api_client

    def test_add_content(self):
        """测试添加章节内容"""
        manager = ContextManager()
        manager.add_content("这是第一章的内容", 1)
        assert len(manager.history) == 1
        assert manager.history[0].content == "这是第一章的内容"
        assert manager.history[0].number == 1

    def test_add_multiple_chapters(self):
        """测试添加多个章节"""
        manager = ContextManager()
        manager.add_content("第一章", 1)
        manager.add_content("第二章", 2)
        manager.add_content("第三章", 3)
        assert len(manager.history) == 3
        assert manager.history[0].number == 1
        assert manager.history[1].number == 2
        assert manager.history[2].number == 3

    def test_get_context_empty(self):
        """测试获取空上下文"""
        manager = ContextManager()
        context = manager.get_context()
        assert context == ""

    def test_get_context_with_history(self):
        """测试获取包含历史章节的上下文"""
        manager = ContextManager()
        manager.add_content("第一章内容", 1)
        manager.add_content("第二章内容", 2)
        context = manager.get_context()
        assert "第1章" in context
        assert "第一章内容" in context
        assert "第2章" in context
        assert "第二章内容" in context

    def test_get_context_keeps_only_recent_3_chapters(self):
        """测试 get_context 只保留最近 3 章"""
        manager = ContextManager()
        manager.add_content("第一章内容", 1)
        manager.add_content("第二章内容", 2)
        manager.add_content("第三章内容", 3)
        manager.add_content("第四章内容", 4)
        manager.add_content("第五章内容", 5)
        context = manager.get_context()
        # 应该只包含最后 3 章
        assert "第3章" in context
        assert "第4章" in context
        assert "第5章" in context
        assert "第1章" not in context
        assert "第2章" not in context

    def test_get_context_with_summaries(self):
        """测试获取包含摘要的上下文"""
        manager = ContextManager()
        manager.summaries = ["这是第一部分摘要", "这是第二部分摘要"]
        manager.add_content("最近章节", 1)
        context = manager.get_context()
        assert "[摘要] 这是第一部分摘要" in context
        assert "[摘要] 这是第二部分摘要" in context
        assert "第1章" in context

    def test_count_tokens_chinese(self):
        """测试中文文本 token 计数"""
        manager = ContextManager()
        chinese_text = "这是一段中文内容"
        tokens = manager._count_tokens(chinese_text)
        # 中文字符约 1 字符 = 1 token
        assert tokens == len(chinese_text)

    def test_count_tokens_english(self):
        """测试英文文本 token 计数"""
        manager = ContextManager()
        english_text = "This is English text"
        tokens = manager._count_tokens(english_text)
        # 英文约 4 字符 = 1 token
        assert tokens == int(len(english_text) / 4)

    def test_count_tokens_mixed(self):
        """测试中英文混合文本 token 计数"""
        manager = ContextManager()
        mixed_text = "这是中文This is English"
        chinese_count = sum(1 for c in mixed_text if '\u4e00' <= c <= '\u9fff')
        other_count = len(mixed_text) - chinese_count
        expected_tokens = chinese_count + int(other_count / 4)
        tokens = manager._count_tokens(mixed_text)
        assert tokens == expected_tokens

    def test_count_tokens_empty(self):
        """测试空文本 token 计数"""
        manager = ContextManager()
        assert manager._count_tokens("") == 0
        assert manager._count_tokens(None) == 0

    def test_total_tokens_empty(self):
        """测试空上下文的总 token 数"""
        manager = ContextManager()
        assert manager._total_tokens() == 0

    def test_total_tokens_with_history(self):
        """测试包含历史章节的总 token 数"""
        manager = ContextManager()
        manager.add_content("这是第一章的内容", 1)
        manager.add_content("这是第二章的内容", 2)
        total = manager._total_tokens()
        # 总 token 数应该是两章的 token 之和
        expected = manager.history[0].tokens + manager.history[1].tokens
        assert total == expected

    def test_total_tokens_with_summaries(self):
        """测试包含摘要的总 token 数"""
        manager = ContextManager()
        manager.summaries = ["摘要内容1", "摘要内容2"]
        manager.add_content("章节内容", 1)
        total = manager._total_tokens()
        summary_tokens = manager._count_tokens("摘要内容1") + manager._count_tokens("摘要内容2")
        chapter_tokens = manager.history[0].tokens
        assert total == summary_tokens + chapter_tokens

    def test_summarize_if_needed_below_threshold(self):
        """测试上下文低于阈值时不触发摘要"""
        manager = ContextManager(max_tokens=10000, api_client=Mock(spec=ClaudeAPIClient))
        manager.add_content("短章节", 1)
        initial_history_len = len(manager.history)
        manager.summarize_if_needed()
        # 历史记录不应该被修改
        assert len(manager.history) == initial_history_len

    def test_summarize_if_needed_above_threshold(self):
        """测试上下文超过阈值时触发摘要"""
        # 创建模拟的 API 客户端
        mock_response = Mock()
        mock_response.text = "这是生成的摘要"
        mock_client = Mock(spec=ClaudeAPIClient)
        mock_client.generate.return_value = mock_response

        manager = ContextManager(max_tokens=100, api_client=mock_client)
        # 添加足够多的内容以超过阈值
        long_content = "这是一段很长的内容" * 20  # 约 300 个字符
        manager.add_content(long_content, 1)
        manager.add_content(long_content, 2)
        manager.add_content(long_content, 3)
        manager.add_content(long_content, 4)

        initial_history_len = len(manager.history)
        manager.summarize_if_needed()

        # 应该生成了摘要
        assert len(manager.summaries) > 0
        # 应该保留了最近 3 章
        assert len(manager.history) == 3

    def test_summarize_if_needed_without_api_client(self):
        """测试没有 API 客户端时抛出异常"""
        manager = ContextManager(max_tokens=100, api_client=None)
        long_content = "这是一段很长的内容" * 20
        # 添加至少 4 章以触发摘要（因为 _summarize_early_chapters 要求 len(history) > 3）
        manager.add_content(long_content, 1)
        manager.add_content(long_content, 2)
        manager.add_content(long_content, 3)
        manager.add_content(long_content, 4)

        with pytest.raises(ContextError) as exc_info:
            manager.summarize_if_needed()

        assert "API 客户端未初始化" in str(exc_info.value)

    def test_summarize_early_chapters_with_less_than_3_chapters(self):
        """测试少于 3 章时不进行摘要"""
        manager = ContextManager()
        mock_response = Mock()
        mock_response.text = "摘要"
        mock_client = Mock(spec=ClaudeAPIClient)
        mock_client.generate.return_value = mock_response

        manager = ContextManager(api_client=mock_client)
        manager.add_content("第一章", 1)
        manager.add_content("第二章", 2)

        initial_history_len = len(manager.history)
        initial_summaries_len = len(manager.summaries)

        manager._summarize_early_chapters()

        # 历史记录和摘要不应该被修改
        assert len(manager.history) == initial_history_len
        assert len(manager.summaries) == initial_summaries_len

    def test_save_to_file(self):
        """测试保存上下文到文件"""
        manager = ContextManager()
        manager.summaries = ["摘要1", "摘要2"]
        manager.add_content("第一章内容", 1)
        manager.add_content("第二章内容", 2)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            filepath = f.name

        try:
            manager.save_to_file(filepath)

            # 验证文件内容
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                assert data['summaries'] == ["摘要1", "摘要2"]
                assert len(data['history']) == 2
                assert data['history'][0]['number'] == 1
                assert data['history'][0]['content'] == "第一章内容"
                assert data['history'][1]['number'] == 2
                assert data['history'][1]['content'] == "第二章内容"
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    def test_load_from_file(self):
        """测试从文件加载上下文"""
        data = {
            'summaries': ["摘要1", "摘要2"],
            'history': [
                {'number': 1, 'content': "第一章内容", 'tokens': 50},
                {'number': 2, 'content': "第二章内容", 'tokens': 60}
            ]
        }

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            filepath = f.name
            json.dump(data, f, ensure_ascii=False, indent=2)

        try:
            manager = ContextManager()
            manager.load_from_file(filepath)

            assert manager.summaries == ["摘要1", "摘要2"]
            assert len(manager.history) == 2
            assert manager.history[0].number == 1
            assert manager.history[0].content == "第一章内容"
            assert manager.history[0].tokens == 50
            assert manager.history[1].number == 2
            assert manager.history[1].content == "第二章内容"
            assert manager.history[1].tokens == 60
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    def test_load_from_file_not_exists(self):
        """测试从不存在的文件加载上下文"""
        manager = ContextManager()
        with pytest.raises(ContextError) as exc_info:
            manager.load_from_file("/nonexistent/file.json")
        assert "上下文文件不存在" in str(exc_info.value)

    def test_load_from_file_invalid_json(self):
        """测试从无效 JSON 文件加载上下文"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            filepath = f.name
            f.write("invalid json content")

        try:
            manager = ContextManager()
            with pytest.raises(ContextError) as exc_info:
                manager.load_from_file(filepath)
            assert "上下文文件格式错误" in str(exc_info.value)
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    def test_verification_context_consistency(self):
        """验证正确性属性 1：上下文一致性，get_context() 必须返回非空内容"""
        manager = ContextManager()
        manager.add_content("这是第一章的内容", 1)
        context = manager.get_context()
        assert context != ""
        assert len(context) > 0

    def test_verification_context_consistency_with_summary(self):
        """验证正确性属性 1：带摘要的上下文一致性"""
        manager = ContextManager()
        manager.summaries = ["摘要内容"]
        context = manager.get_context()
        assert context != ""
        assert len(context) > 0

    def test_verification_token_limit_compliance(self):
        """验证正确性属性 2：Token 限制遵守，_total_tokens() <= max_tokens"""
        manager = ContextManager(max_tokens=1000)
        # 添加内容，但不超过限制
        manager.add_content("这是第一章的内容" * 10, 1)
        manager.add_content("这是第二章的内容" * 10, 2)
        total = manager._total_tokens()
        assert total <= manager.max_tokens

    def test_verification_token_limit_compliance_after_summarization(self):
        """验证正确性属性 2：摘要后的 Token 限制遵守"""
        # 创建模拟的 API 客户端
        mock_response = Mock()
        mock_response.text = "这是生成的摘要"  # 非常短的摘要
        mock_client = Mock(spec=ClaudeAPIClient)
        mock_client.generate.return_value = mock_response

        manager = ContextManager(max_tokens=1000, api_client=mock_client)
        # 添加足够多的内容以触发摘要
        long_content = "这是一段很长的内容" * 20
        manager.add_content(long_content, 1)
        manager.add_content(long_content, 2)
        manager.add_content(long_content, 3)
        manager.add_content(long_content, 4)

        # 触发摘要
        manager.summarize_if_needed()

        # 验证总 token 数不超过限制
        total = manager._total_tokens()
        assert total <= manager.max_tokens