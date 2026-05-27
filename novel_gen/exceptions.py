"""
异常定义
"""


class NovelGenError(Exception):
    """基础异常类"""

    pass


class ConfigError(NovelGenError):
    """配置错误"""

    pass


class APIError(NovelGenError):
    """API 调用错误"""

    pass


class APIRateLimitError(APIError):
    """API 速率限制错误"""

    pass


class ContextError(NovelGenError):
    """上下文管理错误"""

    pass


class FileError(NovelGenError):
    """文件操作错误"""

    pass


class ZhuqueAPIError(NovelGenError):
    """朱雀 API 错误"""

    pass