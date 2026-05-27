"""
Claude API 客户端单元测试
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import anthropic

from novel_gen.api_client import ClaudeAPIClient
from novel_gen.exceptions import APIError, APIRateLimitError


class TestClaudeAPIClient:
    """测试 ClaudeAPIClient 类"""

    def test_creation(self):
        """测试创建 ClaudeAPIClient"""
        client = ClaudeAPIClient(api_key="test-key")
        assert client.api_key == "test-key"
        assert client.model == "claude-3-5-sonnet-20241022"
        assert client.max_retries == 3
        assert client.retry_delay == 1.0

    def test_creation_with_custom_parameters(self):
        """测试使用自定义参数创建"""
        client = ClaudeAPIClient(
            api_key="test-key",
            model="claude-3-opus-20240229",
            max_retries=5,
            retry_delay=2.0,
        )
        assert client.model == "claude-3-opus-20240229"
        assert client.max_retries == 5
        assert client.retry_delay == 2.0

    def test_set_model(self):
        """测试设置模型"""
        client = ClaudeAPIClient(api_key="test-key")
        client.set_model("claude-3-opus-20240229")
        assert client.get_model() == "claude-3-opus-20240229"

    def test_get_model(self):
        """测试获取模型"""
        client = ClaudeAPIClient(api_key="test-key", model="claude-3-opus-20240229")
        assert client.get_model() == "claude-3-opus-20240229"

    @patch("novel_gen.api_client.anthropic.Anthropic")
    def test_generate_success(self, mock_anthropic_class):
        """测试成功生成内容"""
        # 设置 mock
        mock_client = Mock()
        mock_anthropic_class.return_value = mock_client

        mock_message = Mock()
        mock_message.content = [Mock(text="生成的内容")]
        mock_message.usage.input_tokens = 100
        mock_message.usage.output_tokens = 200

        mock_client.messages.create.return_value = mock_message

        # 创建客户端并调用 generate
        client = ClaudeAPIClient(api_key="test-key")
        result = client.generate("测试提示词")

        # 验证结果
        assert result.text == "生成的内容"
        assert result.usage["input_tokens"] == 100
        assert result.usage["output_tokens"] == 200
        assert result.usage["total_tokens"] == 300

        # 验证 API 调用
        mock_client.messages.create.assert_called_once_with(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            temperature=0.7,
            messages=[{"role": "user", "content": "测试提示词"}],
        )

    @patch("novel_gen.api_client.anthropic.Anthropic")
    def test_generate_with_custom_parameters(self, mock_anthropic_class):
        """测试使用自定义参数生成"""
        # 设置 mock
        mock_client = Mock()
        mock_anthropic_class.return_value = mock_client

        mock_message = Mock()
        mock_message.content = [Mock(text="生成的内容")]
        mock_message.usage.input_tokens = 150
        mock_message.usage.output_tokens = 250

        mock_client.messages.create.return_value = mock_message

        # 创建客户端并调用 generate
        client = ClaudeAPIClient(api_key="test-key")
        result = client.generate(
            prompt="测试提示词", max_tokens=3000, temperature=0.9
        )

        # 验证结果
        assert result.text == "生成的内容"

        # 验证 API 调用参数
        mock_client.messages.create.assert_called_once_with(
            model="claude-3-5-sonnet-20241022",
            max_tokens=3000,
            temperature=0.9,
            messages=[{"role": "user", "content": "测试提示词"}],
        )

    @patch("novel_gen.api_client.anthropic.Anthropic")
    @patch("time.sleep")
    def test_rate_limit_error_retry(self, mock_sleep, mock_anthropic_class):
        """测试速率限制错误重试"""
        # 设置 mock：前两次调用抛出速率限制错误，第三次成功
        mock_client = Mock()
        mock_anthropic_class.return_value = mock_client

        mock_message = Mock()
        mock_message.content = [Mock(text="重试后的内容")]
        mock_message.usage.input_tokens = 100
        mock_message.usage.output_tokens = 200

        # 创建 mock response
        mock_response = Mock()
        mock_response.status_code = 429

        mock_client.messages.create.side_effect = [
            anthropic.RateLimitError("Rate limit exceeded", response=mock_response, body=None),
            anthropic.RateLimitError("Rate limit exceeded", response=mock_response, body=None),
            mock_message,
        ]

        # 创建客户端并调用 generate
        client = ClaudeAPIClient(api_key="test-key", max_retries=3, retry_delay=0.1)
        result = client.generate("测试提示词")

        # 验证最终成功
        assert result.text == "重试后的内容"
        assert mock_client.messages.create.call_count == 3

        # 验证重试延迟
        assert mock_sleep.call_count == 2

    @patch("novel_gen.api_client.anthropic.Anthropic")
    @patch("time.sleep")
    def test_rate_limit_error_max_retries(self, mock_sleep, mock_anthropic_class):
        """测试速率限制错误达到最大重试次数"""
        # 设置 mock：所有调用都抛出速率限制错误
        mock_client = Mock()
        mock_anthropic_class.return_value = mock_client

        # 创建 mock response
        mock_response = Mock()
        mock_response.status_code = 429

        mock_client.messages.create.side_effect = anthropic.RateLimitError(
            "Rate limit exceeded", response=mock_response, body=None
        )

        # 创建客户端并调用 generate
        client = ClaudeAPIClient(api_key="test-key", max_retries=2, retry_delay=0.1)

        # 验证抛出 APIRateLimitError
        with pytest.raises(APIRateLimitError) as exc_info:
            client.generate("测试提示词")

        assert "Rate limit exceeded" in str(exc_info.value)
        assert mock_client.messages.create.call_count == 2

    @patch("novel_gen.api_client.anthropic.Anthropic")
    @patch("time.sleep")
    def test_api_error_retry(self, mock_sleep, mock_anthropic_class):
        """测试 API 错误重试"""
        # 设置 mock：前两次调用抛出 API 错误，第三次成功
        mock_client = Mock()
        mock_anthropic_class.return_value = mock_client

        mock_message = Mock()
        mock_message.content = [Mock(text="重试后的内容")]
        mock_message.usage.input_tokens = 100
        mock_message.usage.output_tokens = 200

        # 创建 mock request
        mock_request = Mock()

        mock_client.messages.create.side_effect = [
            anthropic.APIError("API error", request=mock_request, body=None),
            anthropic.APIError("API error", request=mock_request, body=None),
            mock_message,
        ]

        # 创建客户端并调用 generate
        client = ClaudeAPIClient(api_key="test-key", max_retries=3, retry_delay=0.1)
        result = client.generate("测试提示词")

        # 验证最终成功
        assert result.text == "重试后的内容"
        assert mock_client.messages.create.call_count == 3

    @patch("novel_gen.api_client.anthropic.Anthropic")
    @patch("time.sleep")
    def test_api_error_max_retries(self, mock_sleep, mock_anthropic_class):
        """测试 API 错误达到最大重试次数"""
        # 设置 mock：所有调用都抛出 API 错误
        mock_client = Mock()
        mock_anthropic_class.return_value = mock_client

        # 创建 mock request
        mock_request = Mock()

        mock_client.messages.create.side_effect = anthropic.APIError(
            "API error", request=mock_request, body=None
        )

        # 创建客户端并调用 generate
        client = ClaudeAPIClient(api_key="test-key", max_retries=2, retry_delay=0.1)

        # 验证抛出 APIError
        with pytest.raises(APIError) as exc_info:
            client.generate("测试提示词")

        assert "Claude API error: API error" in str(exc_info.value)
        assert mock_client.messages.create.call_count == 2

    @patch("novel_gen.api_client.anthropic.Anthropic")
    @patch("time.sleep")
    def test_timeout_error_retry(self, mock_sleep, mock_anthropic_class):
        """测试超时错误重试"""
        # 设置 mock
        mock_client = Mock()
        mock_anthropic_class.return_value = mock_client

        mock_message = Mock()
        mock_message.content = [Mock(text="重试后的内容")]
        mock_message.usage.input_tokens = 100
        mock_message.usage.output_tokens = 200

        mock_client.messages.create.side_effect = [
            anthropic.APITimeoutError("Request timeout"),
            mock_message,
        ]

        # 创建客户端并调用 generate
        client = ClaudeAPIClient(api_key="test-key", max_retries=2, retry_delay=0.1)
        result = client.generate("测试提示词")

        # 验证最终成功
        assert result.text == "重试后的内容"
        assert mock_client.messages.create.call_count == 2

    @patch("novel_gen.api_client.anthropic.Anthropic")
    @patch("time.sleep")
    def test_connection_error_retry(self, mock_sleep, mock_anthropic_class):
        """测试连接错误重试"""
        # 设置 mock
        mock_client = Mock()
        mock_anthropic_class.return_value = mock_client

        mock_message = Mock()
        mock_message.content = [Mock(text="重试后的内容")]
        mock_message.usage.input_tokens = 100
        mock_message.usage.output_tokens = 200

        # 创建 mock request
        mock_request = Mock()

        mock_client.messages.create.side_effect = [
            anthropic.APIConnectionError(message="Connection failed", request=mock_request),
            mock_message,
        ]

        # 创建客户端并调用 generate
        client = ClaudeAPIClient(api_key="test-key", max_retries=2, retry_delay=0.1)
        result = client.generate("测试提示词")

        # 验证最终成功
        assert result.text == "重试后的内容"
        assert mock_client.messages.create.call_count == 2

    @patch("novel_gen.api_client.anthropic.Anthropic")
    def test_exponential_backoff(self, mock_anthropic_class):
        """测试指数退避策略"""
        # 设置 mock
        mock_client = Mock()
        mock_anthropic_class.return_value = mock_client

        mock_message = Mock()
        mock_message.content = [Mock(text="最终成功")]
        mock_message.usage.input_tokens = 100
        mock_message.usage.output_tokens = 200

        # 第一次、第二次失败，第三次成功
        mock_request = Mock()
        mock_client.messages.create.side_effect = [
            anthropic.APIError("Error 1", request=mock_request, body=None),
            anthropic.APIError("Error 2", request=mock_request, body=None),
            mock_message,
        ]

        with patch("time.sleep") as mock_sleep:
            client = ClaudeAPIClient(api_key="test-key", max_retries=3, retry_delay=1.0)
            result = client.generate("测试提示词")

            # 验证结果
            assert result.text == "最终成功"

            # 验证指数退避：第一次延迟 1 秒，第二次延迟 2 秒
            assert mock_sleep.call_count == 2
            mock_sleep.assert_any_call(1.0)  # 第一次重试：1 * 2^0 = 1.0
            mock_sleep.assert_any_call(2.0)  # 第二次重试：1 * 2^1 = 2.0