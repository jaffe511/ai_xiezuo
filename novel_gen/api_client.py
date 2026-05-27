"""
Claude API 客户端
"""

import time
import anthropic
from typing import Optional

from novel_gen.models import ClaudeResponse
from novel_gen.exceptions import APIError, APIRateLimitError


class ClaudeAPIClient:
    """与 Anthropic Claude API 交互的客户端"""

    def __init__(
        self,
        api_key: str,
        model: str = "claude-3-5-sonnet-20241022",
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        """
        初始化 Claude API 客户端

        Args:
            api_key: Anthropic API 密钥
            model: 要使用的模型名称
            max_retries: 最大重试次数
            retry_delay: 重试延迟（秒）
        """
        self.api_key = api_key
        self.model = model
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.client = anthropic.Anthropic(api_key=api_key)

    def generate(
        self,
        prompt: str,
        max_tokens: int = 2000,
        temperature: float = 0.7,
    ) -> ClaudeResponse:
        """
        生成内容

        Args:
            prompt: 提示词
            max_tokens: 最大生成 token 数
            temperature: 温度参数（0.0-1.0）

        Returns:
            ClaudeResponse: 包含生成文本和使用信息

        Raises:
            APIRateLimitError: API 速率限制错误
            APIError: API 调用错误
        """
        last_error = None

        for attempt in range(self.max_retries):
            try:
                message = self.client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    messages=[{"role": "user", "content": prompt}],
                )
                return ClaudeResponse(
                    text=message.content[0].text,
                    usage={
                        "input_tokens": message.usage.input_tokens,
                        "output_tokens": message.usage.output_tokens,
                        "total_tokens": message.usage.input_tokens + message.usage.output_tokens,
                    },
                )

            except anthropic.RateLimitError as e:
                last_error = APIRateLimitError(str(e))
                if attempt < self.max_retries - 1:
                    # 指数退避
                    delay = self.retry_delay * (2 ** attempt)
                    time.sleep(delay)
                    continue
                else:
                    raise last_error

            except anthropic.APIError as e:
                last_error = APIError(f"Claude API error: {str(e)}")
                if attempt < self.max_retries - 1:
                    # 指数退避
                    delay = self.retry_delay * (2 ** attempt)
                    time.sleep(delay)
                    continue
                else:
                    raise last_error

            except anthropic.APITimeoutError as e:
                last_error = APIError(f"Claude API timeout: {str(e)}")
                if attempt < self.max_retries - 1:
                    delay = self.retry_delay * (2 ** attempt)
                    time.sleep(delay)
                    continue
                else:
                    raise last_error

            except anthropic.APIConnectionError as e:
                last_error = APIError(f"Claude API connection error: {str(e)}")
                if attempt < self.max_retries - 1:
                    delay = self.retry_delay * (2 ** attempt)
                    time.sleep(delay)
                    continue
                else:
                    raise last_error

        # 如果所有重试都失败，抛出最后一个错误
        if last_error:
            raise last_error
        else:
            raise APIError("Failed to generate content after multiple retries")

    def set_model(self, model: str):
        """
        设置使用的模型

        Args:
            model: 模型名称
        """
        self.model = model

    def get_model(self) -> str:
        """
        获取当前使用的模型

        Returns:
            str: 模型名称
        """
        return self.model