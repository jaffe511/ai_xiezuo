"""生成器模块

包含所有内容生成器的实现
"""

import argparse
from abc import ABC, abstractmethod
from typing import Optional

from novel_gen.api_client import ClaudeAPIClient
from novel_gen.models import Context, GenerationResult


class Generator(ABC):
    """所有生成器的基类

    定义生成器的通用接口
    """

    def __init__(self, api_client: ClaudeAPIClient):
        """初始化生成器

        Args:
            api_client: Claude API 客户端
        """
        self.api_client = api_client

    @abstractmethod
    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成内容的核心方法

        Args:
            args: 命令行参数

        Returns:
            生成结果
        """
        pass

    @abstractmethod
    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建发送给 Claude 的提示词

        Args:
            args: 命令行参数
            context: 上下文对象

        Returns:
            构建的提示词
        """
        pass


class ContinueGenerator(Generator):
    """从开头续写模式生成器"""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建续写提示词"""
        return f"请续写以下故事开头，保持风格和语调一致：\n\n{args.prompt}"

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成续写内容"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=2000)
        return GenerationResult(content=response.text, mode='continue')


class OutlineGenerator(Generator):
    """大纲生成模式生成器"""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建大纲提示词"""
        chapters = getattr(args, 'chapters', 10)
        return f"请根据以下主题生成包含 {chapters} 章的故事大纲：\n\n{args.prompt}"

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成大纲内容"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='outline')


class CustomGenerator(Generator):
    """定制化生成模式生成器"""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建定制化提示词"""
        style = getattr(args, 'style', '现代小说')
        characters = getattr(args, 'characters', '')
        background = getattr(args, 'background', '')

        prompt = f"风格：{style}\n"
        if characters:
            prompt += f"角色：{characters}\n"
        if background:
            prompt += f"背景：{background}\n"
        prompt += f"\n请根据以上设定生成故事：\n\n{args.prompt}"

        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成定制化内容"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=2000)
        return GenerationResult(content=response.text, mode='custom')


class SerialGenerator(Generator):
    """长篇连载模式生成器

    注意：暂时不支持自动检测功能，AutoDetectionManager 将在后续任务中实现
    """

    def __init__(self, api_client: ClaudeAPIClient, context_manager, auto_detection_manager=None):
        """初始化连载生成器

        Args:
            api_client: Claude API 客户端
            context_manager: 上下文管理器
            auto_detection_manager: 自动检测管理器（暂未实现）
        """
        super().__init__(api_client)
        self.context_manager = context_manager
        self.auto_detection_manager = auto_detection_manager

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建连载提示词"""
        previous_content = self.context_manager.get_context()
        chapter_num = getattr(args, 'chapter', 1)

        prompt = f"以下是故事的现有内容（到第 {chapter_num - 1} 章）：\n\n{previous_content}\n\n"
        prompt += f"请创作第 {chapter_num} 章："

        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成连载章节内容

        注意：暂时不支持自动检测和重试功能，将在后续任务中实现
        """
        chapter_num = getattr(args, 'chapter', 1)

        # 构建提示词并生成
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=4000)

        # 更新上下文
        self.context_manager.add_content(response.text, chapter_num)
        self.context_manager.summarize_if_needed()

        return GenerationResult(
            content=response.text,
            mode='serial',
            chapter=chapter_num
        )


class WorldBuildingGenerator(Generator):
    """世界观生成模式生成器"""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建世界观提示词"""
        world_type = getattr(args, 'world_type', '通用')
        prompt = f"请为以下主题生成完整的世界观设定，世界观类型：{world_type}\n\n"
        prompt += f"主题：{args.prompt}\n\n"
        prompt += "世界观应包含：时代背景、地理环境、社会制度、魔法/科技系统、种族/势力等要素"
        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成世界观设定"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='world-building')


class CharacterGenerator(Generator):
    """人物设定生成模式生成器"""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建人物设定提示词"""
        role = getattr(args, 'role', '角色')
        prompt = f"请为以下角色生成详细的人物设定，角色定位：{role}\n\n"
        prompt += f"角色名称或描述：{args.prompt}\n\n"
        prompt += "人物设定应包含：外貌特征、性格特点、背景故事、能力/技能、角色关系等信息"
        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成人物设定"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=2000)
        return GenerationResult(content=response.text, mode='character')


class PlotGenerator(Generator):
    """剧情设定生成模式生成器"""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建剧情设定提示词"""
        story_type = getattr(args, 'story_type', '通用')
        prompt = f"请为以下故事构思生成详细的剧情设定，故事类型：{story_type}\n\n"
        prompt += f"故事构思：{args.prompt}\n\n"
        prompt += "剧情设定应包含：主要冲突、情节转折点、角色发展弧线、故事结局等要素"
        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成剧情设定"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='plot')