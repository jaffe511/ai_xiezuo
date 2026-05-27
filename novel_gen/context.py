"""上下文管理模块

管理小说生成的上下文，包括历史章节和摘要
"""

import json
from typing import List, Optional

from novel_gen.api_client import ClaudeAPIClient
from novel_gen.models import Chapter
from novel_gen.exceptions import ContextError


class ContextManager:
    """上下文管理器

    负责管理小说生成的上下文，包括历史章节和摘要
    当上下文接近 token 限制时自动进行摘要
    """

    def __init__(self, max_tokens: int = 100000, api_client: Optional[ClaudeAPIClient] = None):
        """初始化上下文管理器

        Args:
            max_tokens: 最大 token 数量
            api_client: Claude API 客户端，用于生成摘要
        """
        self.max_tokens = max_tokens
        self.api_client = api_client
        self.history: List[Chapter] = []
        self.summaries: List[str] = []

    def add_content(self, content: str, chapter_num: int):
        """添加新章节内容

        Args:
            content: 章节内容
            chapter_num: 章节编号
        """
        chapter = Chapter(
            number=chapter_num,
            content=content,
            tokens=self._count_tokens(content)
        )
        self.history.append(chapter)

    def get_context(self) -> str:
        """获取当前上下文

        Returns:
            当前上下文字符串，包含摘要和最近 3 章的完整内容
        """
        context_parts = []

        # 添加所有摘要
        for summary in self.summaries:
            context_parts.append(f"[摘要] {summary}\n")

        # 添加最近 3 章的完整内容
        for chapter in self.history[-3:]:  # 保留最近3章完整内容
            context_parts.append(f"第{chapter.number}章\n{chapter.content}\n")

        return "\n".join(context_parts)

    def summarize_if_needed(self):
        """如果上下文接近限制，进行摘要

        当总 token 数超过 max_tokens 的 80% 时触发摘要
        """
        if self._total_tokens() > self.max_tokens * 0.8:
            self._summarize_early_chapters()

    def _summarize_early_chapters(self):
        """对早期章节进行摘要

        保留最近 3 章，将早期章节替换为摘要
        """
        if len(self.history) <= 3:
            return

        if not self.api_client:
            raise ContextError("API 客户端未初始化，无法进行摘要")

        # 获取需要摘要的早期章节
        early_chapters = self.history[:-3]
        content_to_summarize = "\n\n".join([f"第{c.number}章\n{c.content}" for c in early_chapters])

        # 使用 Claude API 进行摘要
        prompt = f"""请对以下小说章节内容进行简要摘要，保留关键情节和人物关系：

{content_to_summarize}

摘要要求：
1. 简洁明了，控制在 500 字以内
2. 保留主要情节和关键转折点
3. 保持人物关系清晰
"""

        try:
            response = self.api_client.generate(prompt, max_tokens=1000)
            summary = response.text.strip()
            self.summaries.append(summary)
            # 保留最近 3 章
            self.history = self.history[-3:]
        except Exception as e:
            # 摘要失败时，保留原始内容
            raise ContextError(f"摘要生成失败: {e}")

    def _count_tokens(self, text: str) -> int:
        """估算文本的 token 数量

        使用简单估算方法：中文字符约 1 字符 = 1 token，英文约 4 字符 = 1 token

        Args:
            text: 文本内容

        Returns:
            估算的 token 数量
        """
        if not text:
            return 0

        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        other_chars = len(text) - chinese_chars

        # 中文约 1 字符 = 1 token，英文和其他字符约 4 字符 = 1 token
        return chinese_chars + int(other_chars / 4)

    def _total_tokens(self) -> int:
        """计算当前上下文的总 token 数量

        Returns:
            总 token 数量
        """
        total = 0

        # 计算摘要的 token 数量
        for summary in self.summaries:
            total += self._count_tokens(summary)

        # 计算历史章节的 token 数量
        for chapter in self.history:
            total += chapter.tokens

        return total

    def save_to_file(self, filepath: str):
        """保存上下文到文件

        Args:
            filepath: 文件路径
        """
        data = {
            'summaries': self.summaries,
            'history': [
                {'number': chapter.number, 'content': chapter.content, 'tokens': chapter.tokens}
                for chapter in self.history
            ]
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_from_file(self, filepath: str):
        """从文件加载上下文

        Args:
            filepath: 文件路径
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.summaries = data.get('summaries', [])
                self.history = [
                    Chapter(
                        number=chapter['number'],
                        content=chapter['content'],
                        tokens=chapter.get('tokens', self._count_tokens(chapter['content']))
                    )
                    for chapter in data.get('history', [])
                ]
        except FileNotFoundError:
            raise ContextError(f"上下文文件不存在: {filepath}")
        except json.JSONDecodeError as e:
            raise ContextError(f"上下文文件格式错误: {e}")