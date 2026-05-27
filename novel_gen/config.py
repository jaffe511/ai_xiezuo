"""配置管理模块

管理配置文件的加载和访问
"""

import os
from typing import Dict, Optional

import yaml


class ConfigManager:
    """配置管理器

    负责加载和管理应用程序配置，支持从文件和环境变量读取配置
    """

    def __init__(self, config_path: Optional[str] = None):
        """初始化配置管理器

        Args:
            config_path: 配置文件路径，如果未提供则使用默认路径
        """
        self.config_path = config_path or self._get_default_config_path()
        self.config = self._load_config()

    def _get_default_config_path(self) -> str:
        """获取默认配置文件路径

        Returns:
            默认配置文件的完整路径
        """
        home = os.path.expanduser('~')
        return os.path.join(home, '.novel-gen', 'config.yaml')

    def _load_config(self) -> Dict:
        """加载配置

        优先级：
        1. 环境变量 ANTHROPIC_API_KEY（优先级最高）
        2. 配置文件中的值
        3. 默认配置值

        Returns:
            配置字典
        """
        # 先加载默认配置
        config = self._get_default_config()

        # 如果配置文件存在，则加载并合并配置
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    file_config = yaml.safe_load(f)
                    if file_config:
                        # 配置文件中的值覆盖默认值（除了 api_key）
                        for key, value in file_config.items():
                            if key != 'api_key':
                                config[key] = value
                            # 对于 api_key，只有在环境变量不存在时才使用配置文件中的值
                            elif not os.getenv('ANTHROPIC_API_KEY') and value:
                                config[key] = value
            except Exception as e:
                # 配置文件读取失败时使用默认配置
                pass

        # 环境变量具有最高优先级
        if os.getenv('ANTHROPIC_API_KEY'):
            config['api_key'] = os.getenv('ANTHROPIC_API_KEY')

        return config

    def _get_default_config(self) -> Dict:
        """获取默认配置

        Returns:
            默认配置字典
        """
        return {
            'api_key': '',
            'model': 'claude-3-5-sonnet-20241022',
            'max_tokens': 2000,
            'temperature': 0.7,
            'context_window': 100000
        }

    def get(self, key: str, default=None):
        """获取配置项

        Args:
            key: 配置项键名
            default: 默认值，当配置项不存在时返回

        Returns:
            配置项的值或默认值
        """
        return self.config.get(key, default)