"""输出模块

包含输出格式化和文件写入功能
"""

import json
import os


class OutputFormatter:
    """输出格式化器

    将生成结果格式化为不同格式的输出
    """

    @staticmethod
    def format(result, format_type: str = 'txt') -> str:
        """格式化结果

        Args:
            result: 生成结果对象
            format_type: 输出格式，支持 'txt' 或 'json'

        Returns:
            格式化后的字符串

        Raises:
            ValueError: 不支持的格式类型
        """
        if format_type == 'txt':
            return result.content
        elif format_type == 'json':
            output_data = {
                'mode': result.mode,
                'content': result.content,
                'timestamp': result.timestamp
            }
            # 添加可选字段
            if hasattr(result, 'chapter') and result.chapter is not None:
                output_data['chapter'] = result.chapter
            if hasattr(result, 'usage') and result.usage is not None:
                output_data['usage'] = result.usage
            if hasattr(result, 'detection_result') and result.detection_result is not None:
                output_data['detection_result'] = {
                    'originality_score': result.detection_result.originality_score,
                    'ai_probability': result.detection_result.ai_probability,
                    'similarity_analysis': result.detection_result.similarity_analysis
                }

            return json.dumps(output_data, ensure_ascii=False, indent=2)
        else:
            raise ValueError(f"不支持的格式类型: {format_type}")


class FileWriter:
    """文件写入器

    将内容写入文件
    """

    @staticmethod
    def write(content: str, filepath: str, mode: str = 'w', append: bool = False):
        """写入文件

        Args:
            content: 要写入的内容
            filepath: 文件路径
            mode: 写入模式（'w' 或 'a'）
            append: 是否追加模式

        Raises:
            ValueError: 不支持的写入模式
        """
        if mode not in ('w', 'a'):
            raise ValueError(f"不支持的写入模式: {mode}")

        write_mode = 'a' if append else mode
        with open(filepath, write_mode, encoding='utf-8') as f:
            f.write(content)

    @staticmethod
    def check_overwrite(filepath: str) -> bool:
        """检查是否覆盖已存在的文件

        Args:
            filepath: 文件路径

        Returns:
            如果文件不存在或用户确认覆盖则返回 True
        """
        if not os.path.exists(filepath):
            return True

        response = input(f"文件 {filepath} 已存在，是否覆盖？(y/n): ")
        return response.lower() == 'y'