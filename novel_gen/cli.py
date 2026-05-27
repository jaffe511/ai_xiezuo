"""命令行接口模块

包含参数解析、生成器工厂和主程序入口
"""

import argparse
import logging
import sys
from typing import Optional

from novel_gen.api_client import ClaudeAPIClient
from novel_gen.volcengine_client import VolcengineAPIClient
from novel_gen.config import ConfigManager
from novel_gen.context import ContextManager
from novel_gen.exceptions import NovelGenError
from novel_gen.generators import (
    ContinueGenerator,
    OutlineGenerator,
    CustomGenerator,
    SerialGenerator,
    WorldBuildingGenerator,
    CharacterGenerator,
    PlotGenerator
)
from novel_gen.models import GenerationResult
from novel_gen.output import FileWriter, OutputFormatter


def create_argument_parser() -> argparse.ArgumentParser:
    """创建参数解析器

    Returns:
        配置好的参数解析器
    """
    parser = argparse.ArgumentParser(description='AI Novel Generator')

    # 基本参数
    parser.add_argument('--mode', required=True,
                       choices=['continue', 'outline', 'custom', 'serial',
                               'world-building', 'character', 'plot', 'review', 'detect'],
                       help='生成模式')
    parser.add_argument('--prompt', type=str, help='生成提示词')
    parser.add_argument('--output', type=str, help='输出文件路径')
    parser.add_argument('--format', type=str, choices=['txt', 'json'],
                       default='txt', help='输出格式（txt 或 json）')
    parser.add_argument('--config', type=str, help='配置文件路径')
    parser.add_argument('--verbose', action='store_true', help='详细输出模式')

    # outline 模式参数
    parser.add_argument('--chapters', type=int, default=10,
                       help='大纲章节数（outline 模式）')

    # custom 模式参数
    parser.add_argument('--style', type=str, default='现代小说',
                       help='写作风格（custom 模式）')
    parser.add_argument('--characters', type=str, default='',
                       help='角色描述（custom 模式）')
    parser.add_argument('--background', type=str, default='',
                       help='背景描述（custom 模式）')

    # serial 模式参数
    parser.add_argument('--chapter', type=int, default=1,
                       help='章节编号（serial 模式）')
    parser.add_argument('--context-file', type=str,
                       help='上下文文件路径（serial 模式）')
    parser.add_argument('--skip-detect', action='store_true',
                       help='跳过自动检测（serial 模式）')
    parser.add_argument('--detect-threshold', type=float, default=0.2,
                       help='AI 生成概率阈值（serial 模式）')
    parser.add_argument('--max-retry', type=int, default=3,
                       help='最大重试次数（serial 模式）')

    # world-building 模式参数
    parser.add_argument('--world-type', type=str, default='通用',
                       help='世界观类型（world-building 模式）')

    # character 模式参数
    parser.add_argument('--role', type=str, default='角色',
                       help='角色定位（character 模式）')

    # plot 模式参数
    parser.add_argument('--story-type', type=str, default='通用',
                       help='故事类型（plot 模式）')

    # review 模式参数
    parser.add_argument('--input', type=str, help='输入文件路径（review 模式）')
    parser.add_argument('--focus-areas', type=str, nargs='+',
                       help='重点检查区域（review 模式）')

    return parser


def create_generator(mode: str, config: ConfigManager, context_manager: Optional[ContextManager] = None,
                    auto_detection_manager=None):
    """创建生成器实例

    Args:
        mode: 生成模式
        config: 配置管理器
        context_manager: 上下文管理器（serial 模式需要）
        auto_detection_manager: 自动检测管理器（serial 模式可选）

    Returns:
        生成器实例

    Raises:
        ValueError: 不支持的生成模式
    """
    # 创建 API 客户端（根据配置选择提供商）
    api_provider = config.get('api_provider', 'anthropic')

    if api_provider == 'volcengine':
        # 使用火山引擎客户端
        api_client = VolcengineAPIClient(
            api_key=config.get('api_key'),
            model=config.get('model'),
            endpoint=config.get('api_endpoint', 'https://ark.cn-beijing.volces.com/api/v3/chat/completions'),
            max_retries=3,
            retry_delay=1.0
        )
    else:
        # 使用 Anthropic 客户端
        api_client = ClaudeAPIClient(
            api_key=config.get('api_key'),
            model=config.get('model'),
            max_retries=3,
            retry_delay=1.0
        )

    if mode == 'continue':
        return ContinueGenerator(api_client)
    elif mode == 'outline':
        return OutlineGenerator(api_client)
    elif mode == 'custom':
        return CustomGenerator(api_client)
    elif mode == 'serial':
        if not context_manager:
            context_manager = ContextManager(max_tokens=config.get('context_window'), api_client=api_client)
        return SerialGenerator(api_client, context_manager, auto_detection_manager)
    elif mode == 'world-building':
        return WorldBuildingGenerator(api_client)
    elif mode == 'character':
        return CharacterGenerator(api_client)
    elif mode == 'plot':
        return PlotGenerator(api_client)
    else:
        raise ValueError(f"不支持的生成模式: {mode}")


def output_result(result: GenerationResult, args: argparse.Namespace):
    """输出结果

    Args:
        result: 生成结果
        args: 命令行参数
    """
    formatted_content = OutputFormatter.format(result, args.format)

    if args.output:
        # 输出到文件
        if not FileWriter.check_overwrite(args.output):
            print("操作已取消")
            return
        FileWriter.write(formatted_content, args.output)
        print(f"结果已保存到 {args.output}")
    else:
        # 输出到控制台
        print("\n" + "=" * 50)
        print("生成结果")
        print("=" * 50)
        print(formatted_content)


def handle_error(error: Exception, logger: logging.Logger):
    """处理错误

    Args:
        error: 异常对象
        logger: 日志记录器
    """
    if isinstance(error, NovelGenError):
        logger.error(f"错误: {error}")
    else:
        logger.error(f"未预期的错误: {error}")
        logger.debug("详细错误信息:", exc_info=True)


def main():
    """主程序入口"""
    parser = create_argument_parser()
    args = parser.parse_args()

    # 设置日志
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)

    try:
        # 加载配置
        config = ConfigManager(args.config)

        # 创建必要的组件
        context_manager = None
        auto_detection_manager = None

        # serial 模式需要上下文管理器
        if args.mode == 'serial':
            api_client = ClaudeAPIClient(api_key=config.get('api_key'), model=config.get('model'))
            context_manager = ContextManager(max_tokens=config.get('context_window'), api_client=api_client)

            # 加载上下文文件
            if args.context_file:
                context_manager.load_from_file(args.context_file)
                logger.info(f"已加载上下文文件: {args.context_file}")

        # 创建生成器
        generator = create_generator(args.mode, config, context_manager, auto_detection_manager)

        # 生成内容
        if args.mode in ['review', 'detect']:
            # review 和 detect 模式需要从文件读取输入
            if not args.input:
                raise ValueError(f"{args.mode} 模式需要 --input 参数")

            with open(args.input, 'r', encoding='utf-8') as f:
                text = f.read()

            if args.mode == 'review':
                from novel_gen.review import ReviewAnalyzer
                analyzer = ReviewAnalyzer(generator.api_client)
                result = analyzer.analyze(text, args.focus_areas)
                # 将审稿结果转换为可读格式
                output_text = f"审稿结果（评分: {result.overall_score}/100）\n\n"
                for problem in result.problems:
                    output_text += f"- [{problem.severity}] {problem.location}: {problem.description}\n"
                    output_text += f"  建议: {problem.suggestion}\n\n"
                result = GenerationResult(content=output_text, mode='review')
            else:
                from novel_gen.review import ZhuqueDetector
                zhuque_api_key = config.get('zhuque_api_key', '')
                if not zhuque_api_key:
                    raise ValueError("detect 模式需要配置文件中的 zhuque_api_key")
                detector = ZhuqueDetector(api_key=zhuque_api_key)
                result = detector.detect(text)
                result = GenerationResult(content=result.report, mode='detect')
        else:
            # 其他模式直接生成
            result = generator.generate(args)

            # 保存 serial 模式的上下文
            if args.mode == 'serial' and context_manager:
                if args.context_file:
                    context_manager.save_to_file(args.context_file)
                    logger.info(f"已保存上下文到: {args.context_file}")

        # 输出结果
        output_result(result, args)

    except Exception as e:
        handle_error(e, logger)
        sys.exit(1)


if __name__ == '__main__':
    main()