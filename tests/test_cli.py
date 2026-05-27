"""测试命令行接口模块"""

import argparse
from unittest.mock import Mock, patch

import pytest

from novel_gen.cli import create_argument_parser, create_generator


class TestCreateArgumentParser:
    """测试 create_argument_parser 函数"""

    def test_parser_creation(self):
        """测试创建参数解析器"""
        parser = create_argument_parser()
        assert parser is not None
        assert isinstance(parser, argparse.ArgumentParser)

    def test_parse_basic_arguments(self):
        """测试解析基本参数"""
        parser = create_argument_parser()
        args = parser.parse_args(['--mode', 'continue', '--prompt', '测试提示词'])
        assert args.mode == 'continue'
        assert args.prompt == '测试提示词'
        assert args.format == 'txt'  # 默认值

    def test_parse_with_output(self):
        """测试解析输出参数"""
        parser = create_argument_parser()
        args = parser.parse_args(['--mode', 'outline', '--prompt', '测试', '--output', 'output.txt'])
        assert args.output == 'output.txt'

    def test_parse_with_format(self):
        """测试解析格式参数"""
        parser = create_argument_parser()
        args = parser.parse_args(['--mode', 'custom', '--format', 'json'])
        assert args.format == 'json'

    def test_parse_outline_mode_parameters(self):
        """测试解析 outline 模式参数"""
        parser = create_argument_parser()
        args = parser.parse_args(['--mode', 'outline', '--chapters', '20'])
        assert args.chapters == 20

    def test_parse_custom_mode_parameters(self):
        """测试解析 custom 模式参数"""
        parser = create_argument_parser()
        args = parser.parse_args([
            '--mode', 'custom',
            '--style', '科幻',
            '--characters', '主角、配角',
            '--background', '未来世界'
        ])
        assert args.style == '科幻'
        assert args.characters == '主角、配角'
        assert args.background == '未来世界'

    def test_parse_serial_mode_parameters(self):
        """测试解析 serial 模式参数"""
        parser = create_argument_parser()
        args = parser.parse_args([
            '--mode', 'serial',
            '--chapter', '5',
            '--context-file', 'context.json',
            '--skip-detect',
            '--detect-threshold', '0.3',
            '--max-retry', '5'
        ])
        assert args.chapter == 5
        assert args.context_file == 'context.json'
        assert args.skip_detect is True
        assert args.detect_threshold == 0.3
        assert args.max_retry == 5

    def test_parse_world_building_mode_parameters(self):
        """测试解析 world-building 模式参数"""
        parser = create_argument_parser()
        args = parser.parse_args(['--mode', 'world-building', '--world-type', '科幻'])
        assert args.world_type == '科幻'

    def test_parse_character_mode_parameters(self):
        """测试解析 character 模式参数"""
        parser = create_argument_parser()
        args = parser.parse_args(['--mode', 'character', '--role', '主角'])
        assert args.role == '主角'

    def test_parse_plot_mode_parameters(self):
        """测试解析 plot 模式参数"""
        parser = create_argument_parser()
        args = parser.parse_args(['--mode', 'plot', '--story-type', '冒险'])
        assert args.story_type == '冒险'

    def test_parse_review_mode_parameters(self):
        """测试解析 review 模式参数"""
        parser = create_argument_parser()
        args = parser.parse_args([
            '--mode', 'review',
            '--input', 'input.txt',
            '--focus-areas', '语法', '逻辑'
        ])
        assert args.input == 'input.txt'
        assert args.focus_areas == ['语法', '逻辑']

    def test_invalid_mode(self):
        """测试无效模式"""
        parser = create_argument_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(['--mode', 'invalid'])


class TestCreateGenerator:
    """测试 create_generator 函数"""

    def test_create_continue_generator(self):
        """测试创建 continue 生成器"""
        mock_config = Mock()
        mock_config.get.return_value = 'test-api-key'
        generator = create_generator('continue', mock_config)
        assert generator.__class__.__name__ == 'ContinueGenerator'

    def test_create_outline_generator(self):
        """测试创建 outline 生成器"""
        mock_config = Mock()
        mock_config.get.return_value = 'test-api-key'
        generator = create_generator('outline', mock_config)
        assert generator.__class__.__name__ == 'OutlineGenerator'

    def test_create_custom_generator(self):
        """测试创建 custom 生成器"""
        mock_config = Mock()
        mock_config.get.return_value = 'test-api-key'
        generator = create_generator('custom', mock_config)
        assert generator.__class__.__name__ == 'CustomGenerator'

    def test_create_world_building_generator(self):
        """测试创建 world-building 生成器"""
        mock_config = Mock()
        mock_config.get.return_value = 'test-api-key'
        generator = create_generator('world-building', mock_config)
        assert generator.__class__.__name__ == 'WorldBuildingGenerator'

    def test_create_character_generator(self):
        """测试创建 character 生成器"""
        mock_config = Mock()
        mock_config.get.return_value = 'test-api-key'
        generator = create_generator('character', mock_config)
        assert generator.__class__.__name__ == 'CharacterGenerator'

    def test_create_plot_generator(self):
        """测试创建 plot 生成器"""
        mock_config = Mock()
        mock_config.get.return_value = 'test-api-key'
        generator = create_generator('plot', mock_config)
        assert generator.__class__.__name__ == 'PlotGenerator'

    def test_create_serial_generator_with_context(self):
        """测试创建 serial 生成器（带上下文）"""
        mock_config = Mock()
        mock_config.get.return_value = 'test-api-key'
        mock_context_manager = Mock()
        generator = create_generator('serial', mock_config, mock_context_manager)
        assert generator.__class__.__name__ == 'SerialGenerator'

    def test_create_serial_generator_without_context(self):
        """测试创建 serial 生成器（无上下文）"""
        mock_config = Mock()
        mock_config.get.return_value = 'test-api-key'
        generator = create_generator('serial', mock_config)
        assert generator.__class__.__name__ == 'SerialGenerator'
        assert generator.context_manager is not None

    def test_create_invalid_generator(self):
        """测试创建无效生成器"""
        mock_config = Mock()
        mock_config.get.return_value = 'test-api-key'
        with pytest.raises(ValueError) as exc_info:
            create_generator('invalid', mock_config)
        assert "不支持的生成模式" in str(exc_info.value)