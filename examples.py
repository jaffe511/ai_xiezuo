#!/usr/bin/env python3
"""
AI Novel Generator - 使用示例

展示如何使用 AI Novel Generator 的各个功能
"""

import argparse
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from novel_gen.config import ConfigManager
from novel_gen.context import ContextManager
from novel_gen.exceptions import NovelGenError
from novel_gen.models import GenerationResult
from novel_gen.output import OutputFormatter, FileWriter


def example_1_basic_usage():
    """示例 1: 基本使用"""
    print("=" * 60)
    print("示例 1: 基本使用 - 创建生成结果")
    print("=" * 60)

    result = GenerationResult(
        content="这是生成的小说内容...",
        mode="continue",
        chapter=1
    )

    # 格式化输出
    txt_output = OutputFormatter.format(result, 'txt')
    print("\nTXT 格式:")
    print(txt_output)

    json_output = OutputFormatter.format(result, 'json')
    print("\nJSON 格式:")
    print(json_output)


def example_2_context_management():
    """示例 2: 上下文管理"""
    print("\n" + "=" * 60)
    print("示例 2: 上下文管理 - 管理小说章节")
    print("=" * 60)

    # 创建上下文管理器
    context_manager = ContextManager(max_tokens=10000)

    # 添加章节
    print("\n添加章节...")
    context_manager.add_content("第一章：故事的开始\n这是第一章的内容...", 1)
    context_manager.add_content("第二章：冒险开始\n这是第二章的内容...", 2)
    context_manager.add_content("第三章：发现真相\n这是第三章的内容...", 3)

    # 获取上下文
    print("\n当前上下文:")
    context = context_manager.get_context()
    print(context[:200] + "...")  # 只显示前 200 字符

    # 统计信息
    print(f"\n历史章节数: {len(context_manager.history)}")
    print(f"总 token 数: {context_manager._total_tokens()}")


def example_3_file_operations():
    """示例 3: 文件操作"""
    print("\n" + "=" * 60)
    print("示例 3: 文件操作 - 写入和读取")
    print("=" * 60)

    # 创建测试内容
    result = GenerationResult(
        content="这是要保存的小说内容",
        mode="continue"
    )

    # 格式化为 TXT
    content = OutputFormatter.format(result, 'txt')

    # 写入文件
    output_file = "/tmp/test_novel.txt"
    FileWriter.write(content, output_file)
    print(f"\n已写入文件: {output_file}")

    # 读取文件
    with open(output_file, 'r', encoding='utf-8') as f:
        file_content = f.read()
    print(f"\n文件内容: {file_content}")


def example_4_config_management():
    """示例 4: 配置管理"""
    print("\n" + "=" * 60)
    print("示例 4: 配置管理 - 加载和访问配置")
    print("=" * 60)

    # 加载配置
    config = ConfigManager()

    # 访问配置
    print(f"\nAPI Key: {config.get('api_key', '未设置')}")
    print(f"Model: {config.get('model')}")
    print(f"Max Tokens: {config.get('max_tokens')}")
    print(f"Temperature: {config.get('temperature')}")
    print(f"Context Window: {config.get('context_window')}")


def example_5_error_handling():
    """示例 5: 错误处理"""
    print("\n" + "=" * 60)
    print("示例 5: 错误处理 - 捕获和处理异常")
    print("=" * 60)

    from novel_gen.exceptions import ConfigError, ContextError

    try:
        # 模拟配置错误
        raise ConfigError("配置文件格式错误: 缺少 api_key")
    except NovelGenError as e:
        print(f"\n捕获到异常: {type(e).__name__}")
        print(f"错误消息: {e}")
        print("错误已正确处理")


def example_6_cli_usage():
    """示例 6: CLI 使用"""
    print("\n" + "=" * 60)
    print("示例 6: CLI 使用 - 命令行参数")
    print("=" * 60)

    # 创建参数解析器
    from novel_gen.cli import create_argument_parser
    parser = create_argument_parser()

    # 示例命令
    examples = [
        "python -m novel_gen --mode continue --prompt '故事开头' --output output.txt",
        "python -m novel_gen --mode outline --prompt '科幻冒险' --chapters 10",
        "python -m novel_gen --mode custom --style '奇幻' --prompt '英雄故事'",
        "python -m novel_gen --mode serial --chapter 1 --prompt '第一章'",
        "python -m novel_gen --mode world-building --world-type '科幻' --prompt '未来世界'",
        "python -m novel_gen --mode character --role '主角' --prompt '英雄'",
        "python -m novel_gen --mode plot --story-type '冒险' --prompt '拯救世界'",
    ]

    print("\n常用命令示例:")
    for i, cmd in enumerate(examples, 1):
        print(f"{i}. {cmd}")


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("AI Novel Generator - 使用示例")
    print("=" * 60)

    try:
        # 运行所有示例
        example_1_basic_usage()
        example_2_context_management()
        example_3_file_operations()
        example_4_config_management()
        example_5_error_handling()
        example_6_cli_usage()

        print("\n" + "=" * 60)
        print("所有示例运行完成！")
        print("=" * 60)
        print("\n注意：实际使用 AI 生成功能需要配置有效的 Anthropic API 密钥")
        print("配置文件: ~/.novel-gen/config.yaml")
        print("或设置环境变量: export ANTHROPIC_API_KEY='your-api-key'")

    except Exception as e:
        print(f"\n示例运行出错: {e}")


if __name__ == '__main__':
    main()