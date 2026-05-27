"""
火山引擎 API 客户端（使用官方 SDK）

支持火山引擎 DeepSeek、豆包等模型的 API 客户端
"""

import time
from typing import Optional

from volcenginesdkarkruntime import Ark

from novel_gen.models import ClaudeResponse
from novel_gen.exceptions import APIError, APIRateLimitError


class VolcengineAPIClient:
    """与火山引擎 API 交互的客户端（使用官方 SDK）"""

    def __init__(
        self,
        api_key: str,
        model: str = "deepseek-v4-flash-260425",
        endpoint: str = "https://ark.cn-beijing.volces.com/api/v3",
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        """
        初始化火山引擎 API 客户端

        Args:
            api_key: 火山引擎 API 密钥
            model: 要使用的模型名称
            endpoint: API 端点
            max_retries: 最大重试次数
            retry_delay: 重试延迟（秒）
        """
        self.api_key = api_key
        self.model = model
        self.endpoint = endpoint
        self.max_retries = max_retries
        self.retry_delay = retry_delay

        # 初始化 Ark 客户端
        self.client = Ark(api_key=api_key)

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
                # 调用火山引擎聊天 API
                completion = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=max_tokens,
                    temperature=temperature,
                )

                # 解析响应
                content = completion.choices[0].message.content
                usage = completion.usage

                # 提取 token 使用信息
                input_tokens = getattr(usage, 'prompt_tokens', 0)
                output_tokens = getattr(usage, 'completion_tokens', 0)

                return ClaudeResponse(
                    text=content,
                    usage={
                        "input_tokens": input_tokens,
                        "output_tokens": output_tokens,
                        "total_tokens": input_tokens + output_tokens,
                    },
                )

            except Exception as e:
                error_str = str(e)
                
                # 判断错误类型
                if "rate limit" in error_str.lower() or "429" in error_str:
                    last_error = APIRateLimitError(f"火山引擎 API 速率限制: {error_str}")
                else:
                    last_error = APIError(f"火山引擎 API 错误: {error_str}")

                if attempt < self.max_retries - 1:
                    # 指数退避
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


# 为了兼容性，创建一个别名
ClaudeAPIClient = VolcengineAPIClient