"""测试生成器模块"""

import argparse
from unittest.mock import Mock, patch

import pytest

from novel_gen.generators import (
    ContinueGenerator,
    OutlineGenerator,
    CustomGenerator,
    SerialGenerator,
    WorldBuildingGenerator,
    CharacterGenerator,
    PlotGenerator,
    Generator
)
from novel_gen.api_client import ClaudeAPIClient
from novel_gen.models import GenerationResult


class TestGenerator:
    """测试 Generator 基类"""

    def test_abstract_class(self):
        """测试 Generator 是抽象类"""
        assert hasattr(Generator, '__abstractmethods__')

    def test_concrete_generator_instantiation(self):
        """测试具体生成器可以实例化"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = ContinueGenerator(mock_api_client)
        assert isinstance(generator, Generator)


class TestContinueGenerator:
    """测试 ContinueGenerator 类"""

    def test_build_prompt(self):
        """测试构建续写提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = ContinueGenerator(mock_api_client)
        args = argparse.Namespace(prompt="这是一个故事开头")
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "请续写以下故事开头" in prompt
        assert "这是一个故事开头" in prompt

    @patch.object(ContinueGenerator, 'build_prompt')
    def test_generate(self, mock_build_prompt):
        """测试生成续写内容"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_response = Mock()
        mock_response.text = "这是续写的内容"
        mock_api_client.generate.return_value = mock_response

        generator = ContinueGenerator(mock_api_client)
        mock_build_prompt.return_value = "测试提示词"

        args = argparse.Namespace(prompt="故事开头")
        result = generator.generate(args)

        assert isinstance(result, GenerationResult)
        assert result.content == "这是续写的内容"
        assert result.mode == 'continue'
        mock_api_client.generate.assert_called_once()


class TestOutlineGenerator:
    """测试 OutlineGenerator 类"""

    def test_build_prompt_with_default_chapters(self):
        """测试使用默认章节数构建大纲提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = OutlineGenerator(mock_api_client)
        args = argparse.Namespace(prompt="科幻故事")
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "10 章" in prompt
        assert "科幻故事" in prompt

    def test_build_prompt_with_custom_chapters(self):
        """测试使用自定义章节数构建大纲提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = OutlineGenerator(mock_api_client)
        args = argparse.Namespace(prompt="科幻故事", chapters=20)
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "20 章" in prompt
        assert "科幻故事" in prompt

    @patch.object(OutlineGenerator, 'build_prompt')
    def test_generate(self, mock_build_prompt):
        """测试生成大纲内容"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_response = Mock()
        mock_response.text = "这是大纲内容"
        mock_api_client.generate.return_value = mock_response

        generator = OutlineGenerator(mock_api_client)
        mock_build_prompt.return_value = "测试提示词"

        args = argparse.Namespace(prompt="科幻故事", chapters=10)
        result = generator.generate(args)

        assert isinstance(result, GenerationResult)
        assert result.content == "这是大纲内容"
        assert result.mode == 'outline'


class TestCustomGenerator:
    """测试 CustomGenerator 类"""

    def test_build_prompt_with_all_parameters(self):
        """测试使用所有参数构建定制化提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = CustomGenerator(mock_api_client)
        args = argparse.Namespace(
            prompt="故事内容",
            style="奇幻小说",
            characters="主角、配角",
            background="中世纪欧洲"
        )
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "风格：奇幻小说" in prompt
        assert "角色：主角、配角" in prompt
        assert "背景：中世纪欧洲" in prompt
        assert "故事内容" in prompt

    def test_build_prompt_with_minimal_parameters(self):
        """测试使用最小参数构建定制化提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = CustomGenerator(mock_api_client)
        args = argparse.Namespace(prompt="故事内容")
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "风格：现代小说" in prompt
        assert "故事内容" in prompt
        assert "角色：" not in prompt
        assert "背景：" not in prompt

    @patch.object(CustomGenerator, 'build_prompt')
    def test_generate(self, mock_build_prompt):
        """测试生成定制化内容"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_response = Mock()
        mock_response.text = "这是定制化内容"
        mock_api_client.generate.return_value = mock_response

        generator = CustomGenerator(mock_api_client)
        mock_build_prompt.return_value = "测试提示词"

        args = argparse.Namespace(prompt="故事内容", style="奇幻小说")
        result = generator.generate(args)

        assert isinstance(result, GenerationResult)
        assert result.content == "这是定制化内容"
        assert result.mode == 'custom'


class TestSerialGenerator:
    """测试 SerialGenerator 类"""

    def test_initialization(self):
        """测试初始化连载生成器"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_context_manager = Mock()
        mock_auto_detection_manager = Mock()

        generator = SerialGenerator(
            mock_api_client,
            mock_context_manager,
            mock_auto_detection_manager
        )

        assert generator.api_client == mock_api_client
        assert generator.context_manager == mock_context_manager
        assert generator.auto_detection_manager == mock_auto_detection_manager

    def test_initialization_without_auto_detection(self):
        """测试不使用自动检测的初始化"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_context_manager = Mock()

        generator = SerialGenerator(mock_api_client, mock_context_manager)

        assert generator.api_client == mock_api_client
        assert generator.context_manager == mock_context_manager
        assert generator.auto_detection_manager is None

    def test_build_prompt(self):
        """测试构建连载提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_context_manager = Mock()
        mock_context_manager.get_context.return_value = "前几章内容"

        generator = SerialGenerator(mock_api_client, mock_context_manager)
        args = argparse.Namespace(chapter=5)
        context = Mock()

        prompt = generator.build_prompt(args, context)

        assert "到第 4 章" in prompt
        assert "前几章内容" in prompt
        assert "请创作第 5 章" in prompt

    @patch.object(SerialGenerator, 'build_prompt')
    def test_generate(self, mock_build_prompt):
        """测试生成连载章节内容"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_response = Mock()
        mock_response.text = "这是第 1 章的内容"
        mock_api_client.generate.return_value = mock_response

        mock_context_manager = Mock()
        generator = SerialGenerator(mock_api_client, mock_context_manager)
        mock_build_prompt.return_value = "测试提示词"

        args = argparse.Namespace(chapter=1)
        result = generator.generate(args)

        assert isinstance(result, GenerationResult)
        assert result.content == "这是第 1 章的内容"
        assert result.mode == 'serial'
        assert result.chapter == 1

        # 验证上下文被更新
        mock_context_manager.add_content.assert_called_once_with("这是第 1 章的内容", 1)
        mock_context_manager.summarize_if_needed.assert_called_once()


class TestWorldBuildingGenerator:
    """测试 WorldBuildingGenerator 类"""

    def test_build_prompt_with_default_type(self):
        """测试使用默认类型构建世界观提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = WorldBuildingGenerator(mock_api_client)
        args = argparse.Namespace(prompt="赛博朋克")
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "世界观类型：通用" in prompt
        assert "赛博朋克" in prompt
        assert "时代背景、地理环境" in prompt

    def test_build_prompt_with_custom_type(self):
        """测试使用自定义类型构建世界观提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = WorldBuildingGenerator(mock_api_client)
        args = argparse.Namespace(prompt="赛博朋克", world_type="科幻")
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "世界观类型：科幻" in prompt
        assert "赛博朋克" in prompt

    @patch.object(WorldBuildingGenerator, 'build_prompt')
    def test_generate(self, mock_build_prompt):
        """测试生成世界观设定"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_response = Mock()
        mock_response.text = "这是世界观设定"
        mock_api_client.generate.return_value = mock_response

        generator = WorldBuildingGenerator(mock_api_client)
        mock_build_prompt.return_value = "测试提示词"

        args = argparse.Namespace(prompt="赛博朋克", world_type="科幻")
        result = generator.generate(args)

        assert isinstance(result, GenerationResult)
        assert result.content == "这是世界观设定"
        assert result.mode == 'world-building'


class TestCharacterGenerator:
    """测试 CharacterGenerator 类"""

    def test_build_prompt_with_default_role(self):
        """测试使用默认角色定位构建人物设定提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = CharacterGenerator(mock_api_client)
        args = argparse.Namespace(prompt="主角")
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "角色定位：角色" in prompt
        assert "主角" in prompt
        assert "外貌特征、性格特点" in prompt

    def test_build_prompt_with_custom_role(self):
        """测试使用自定义角色定位构建人物设定提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = CharacterGenerator(mock_api_client)
        args = argparse.Namespace(prompt="反派", role="主要反派")
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "角色定位：主要反派" in prompt
        assert "反派" in prompt

    @patch.object(CharacterGenerator, 'build_prompt')
    def test_generate(self, mock_build_prompt):
        """测试生成人物设定"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_response = Mock()
        mock_response.text = "这是人物设定"
        mock_api_client.generate.return_value = mock_response

        generator = CharacterGenerator(mock_api_client)
        mock_build_prompt.return_value = "测试提示词"

        args = argparse.Namespace(prompt="主角", role="主要角色")
        result = generator.generate(args)

        assert isinstance(result, GenerationResult)
        assert result.content == "这是人物设定"
        assert result.mode == 'character'


class TestPlotGenerator:
    """测试 PlotGenerator 类"""

    def test_build_prompt_with_default_type(self):
        """测试使用默认类型构建剧情设定提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = PlotGenerator(mock_api_client)
        args = argparse.Namespace(prompt="复仇故事")
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "故事类型：通用" in prompt
        assert "复仇故事" in prompt
        assert "主要冲突、情节转折点" in prompt

    def test_build_prompt_with_custom_type(self):
        """测试使用自定义类型构建剧情设定提示词"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        generator = PlotGenerator(mock_api_client)
        args = argparse.Namespace(prompt="爱情故事", story_type="爱情")
        context = Mock()

        prompt = generator.build_prompt(args, context)
        assert "故事类型：爱情" in prompt
        assert "爱情故事" in prompt

    @patch.object(PlotGenerator, 'build_prompt')
    def test_generate(self, mock_build_prompt):
        """测试生成剧情设定"""
        mock_api_client = Mock(spec=ClaudeAPIClient)
        mock_response = Mock()
        mock_response.text = "这是剧情设定"
        mock_api_client.generate.return_value = mock_response

        generator = PlotGenerator(mock_api_client)
        mock_build_prompt.return_value = "测试提示词"

        args = argparse.Namespace(prompt="复仇故事", story_type="冒险")
        result = generator.generate(args)

        assert isinstance(result, GenerationResult)
        assert result.content == "这是剧情设定"
        assert result.mode == 'plot'