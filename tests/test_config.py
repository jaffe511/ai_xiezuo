"""测试配置管理器模块"""

import os
import tempfile
from unittest.mock import patch

import pytest
import yaml

from novel_gen.config import ConfigManager


class TestConfigManager:
    """测试 ConfigManager 类"""

    def test_creation_with_default_path(self):
        """测试使用默认路径创建配置管理器"""
        manager = ConfigManager()
        assert manager.config_path.endswith('.novel-gen/config.yaml')
        assert isinstance(manager.config, dict)

    def test_creation_with_custom_path(self):
        """测试使用自定义路径创建配置管理器"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'config.yaml')
            manager = ConfigManager(config_path)
            assert manager.config_path == config_path

    def test_default_config_loading(self):
        """测试默认配置加载"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'config.yaml')
            manager = ConfigManager(config_path)
            assert manager.get('api_key') == ''
            assert manager.get('model') == 'claude-3-5-sonnet-20241022'
            assert manager.get('max_tokens') == 2000
            assert manager.get('temperature') == 0.7
            assert manager.get('context_window') == 100000

    def test_get_with_existing_key(self):
        """测试获取存在的配置项"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'config.yaml')
            manager = ConfigManager(config_path)
            assert manager.get('model') == 'claude-3-5-sonnet-20241022'

    def test_get_with_non_existing_key(self):
        """测试获取不存在的配置项"""
        manager = ConfigManager()
        assert manager.get('non_existent_key') is None

    def test_get_with_default_value(self):
        """测试获取不存在的配置项并提供默认值"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'config.yaml')
            manager = ConfigManager(config_path)
            assert manager.get('non_existent_key', 'default') == 'default'

    @patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'test-api-key-from-env'})
    def test_environment_variable_priority(self):
        """测试环境变量优先级"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'config.yaml')
            manager = ConfigManager(config_path)
            assert manager.get('api_key') == 'test-api-key-from-env'

    def test_config_file_reading(self):
        """测试配置文件读取"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'config.yaml')
            config_data = {
                'api_key': 'test-api-key-from-file',
                'model': 'claude-3-opus-20240229',
                'max_tokens': 4000
            }
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_data, f, allow_unicode=True)

            manager = ConfigManager(config_path)
            # 当环境变量不存在时，应该使用配置文件中的值
            assert manager.get('api_key') == 'test-api-key-from-file'
            assert manager.get('model') == 'claude-3-opus-20240229'
            assert manager.get('max_tokens') == 4000
            # 配置文件中未指定的项使用默认值
            assert manager.get('temperature') == 0.7

    @patch.dict(os.environ, {'ANTHROPIC_API_KEY': 'test-api-key-from-env'})
    def test_environment_variable_overrides_file(self):
        """测试环境变量覆盖配置文件中的值"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'config.yaml')
            config_data = {
                'api_key': 'test-api-key-from-file',
                'model': 'claude-3-opus-20240229'
            }
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_data, f, allow_unicode=True)

            manager = ConfigManager(config_path)
            # 环境变量应该覆盖配置文件中的 api_key
            assert manager.get('api_key') == 'test-api-key-from-env'
            # 配置文件中的其他值应该生效
            assert manager.get('model') == 'claude-3-opus-20240229'

    def test_config_file_not_exists(self):
        """测试配置文件不存在时使用默认配置"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'non_existent_config.yaml')
            manager = ConfigManager(config_path)
            # 应该使用默认配置
            assert manager.get('model') == 'claude-3-5-sonnet-20241022'
            assert manager.get('max_tokens') == 2000

    def test_config_file_invalid_yaml(self):
        """测试配置文件为无效 YAML 时使用默认配置"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'invalid_config.yaml')
            with open(config_path, 'w', encoding='utf-8') as f:
                f.write('invalid: yaml: content: [')

            manager = ConfigManager(config_path)
            # 应该使用默认配置，不抛出异常
            assert manager.get('model') == 'claude-3-5-sonnet-20241022'

    def test_config_file_empty(self):
        """测试配置文件为空时使用默认配置"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'empty_config.yaml')
            with open(config_path, 'w', encoding='utf-8') as f:
                f.write('')

            manager = ConfigManager(config_path)
            # 应该使用默认配置
            assert manager.get('model') == 'claude-3-5-sonnet-20241022'

    def test_api_key_from_file_when_env_not_set(self):
        """测试环境变量未设置时使用配置文件中的 API 密钥"""
        # 确保环境变量未设置
        if 'ANTHROPIC_API_KEY' in os.environ:
            del os.environ['ANTHROPIC_API_KEY']

        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'config.yaml')
            config_data = {
                'api_key': 'test-api-key-from-file'
            }
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(config_data, f, allow_unicode=True)

            manager = ConfigManager(config_path)
            assert manager.get('api_key') == 'test-api-key-from-file'

    @patch.dict(os.environ, {}, clear=True)
    def test_api_key_empty_when_both_missing(self):
        """测试环境变量和配置文件都没有 API 密钥时返回空字符串"""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_path = os.path.join(tmpdir, 'config.yaml')
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump({'model': 'claude-3-opus-20240229'}, f)

            manager = ConfigManager(config_path)
            assert manager.get('api_key') == ''

    def test_get_default_config_method(self):
        """测试 _get_default_config 方法返回正确的默认配置"""
        manager = ConfigManager()
        default_config = manager._get_default_config()
        assert isinstance(default_config, dict)
        assert 'api_key' in default_config
        assert 'model' in default_config
        assert 'max_tokens' in default_config
        assert 'temperature' in default_config
        assert 'context_window' in default_config
        assert default_config['model'] == 'claude-3-5-sonnet-20241022'
        assert default_config['max_tokens'] == 2000
        assert default_config['temperature'] == 0.7
        assert default_config['context_window'] == 100000