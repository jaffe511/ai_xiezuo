"""
异常处理单元测试
"""

import pytest

from novel_gen.exceptions import (
    NovelGenError,
    ConfigError,
    APIError,
    APIRateLimitError,
    ContextError,
    FileError,
    ZhuqueAPIError,
)


class TestNovelGenError:
    """测试基础异常类"""

    def test_creation(self):
        """测试创建基础异常"""
        error = NovelGenError("基础错误")
        assert str(error) == "基础错误"

    def test_inheritance(self):
        """测试继承关系"""
        error = NovelGenError("错误")
        assert isinstance(error, Exception)

    def test_raise(self):
        """测试抛出异常"""
        with pytest.raises(NovelGenError):
            raise NovelGenError("抛出异常")


class TestConfigError:
    """测试配置错误"""

    def test_creation(self):
        """测试创建配置错误"""
        error = ConfigError("配置文件未找到")
        assert str(error) == "配置文件未找到"

    def test_inheritance(self):
        """测试继承关系"""
        error = ConfigError("错误")
        assert isinstance(error, NovelGenError)
        assert isinstance(error, Exception)

    def test_raise(self):
        """测试抛出配置错误"""
        with pytest.raises(ConfigError):
            raise ConfigError("API密钥缺失")


class TestAPIError:
    """测试API错误"""

    def test_creation(self):
        """测试创建API错误"""
        error = APIError("API调用失败")
        assert str(error) == "API调用失败"

    def test_inheritance(self):
        """测试继承关系"""
        error = APIError("错误")
        assert isinstance(error, NovelGenError)
        assert isinstance(error, Exception)

    def test_raise(self):
        """测试抛出API错误"""
        with pytest.raises(APIError):
            raise APIError("连接超时")


class TestAPIRateLimitError:
    """测试API速率限制错误"""

    def test_creation(self):
        """测试创建速率限制错误"""
        error = APIRateLimitError("超过速率限制")
        assert str(error) == "超过速率限制"

    def test_inheritance(self):
        """测试继承关系"""
        error = APIRateLimitError("错误")
        assert isinstance(error, APIError)
        assert isinstance(error, NovelGenError)
        assert isinstance(error, Exception)

    def test_raise(self):
        """测试抛出速率限制错误"""
        with pytest.raises(APIRateLimitError):
            raise APIRateLimitError("每分钟请求次数超限")


class TestContextError:
    """测试上下文错误"""

    def test_creation(self):
        """测试创建上下文错误"""
        error = ContextError("上下文加载失败")
        assert str(error) == "上下文加载失败"

    def test_inheritance(self):
        """测试继承关系"""
        error = ContextError("错误")
        assert isinstance(error, NovelGenError)
        assert isinstance(error, Exception)

    def test_raise(self):
        """测试抛出上下文错误"""
        with pytest.raises(ContextError):
            raise ContextError("上下文文件格式错误")


class TestFileError:
    """测试文件错误"""

    def test_creation(self):
        """测试创建文件错误"""
        error = FileError("文件写入失败")
        assert str(error) == "文件写入失败"

    def test_inheritance(self):
        """测试继承关系"""
        error = FileError("错误")
        assert isinstance(error, NovelGenError)
        assert isinstance(error, Exception)

    def test_raise(self):
        """测试抛出文件错误"""
        with pytest.raises(FileError):
            raise FileError("文件权限不足")


class TestZhuqueAPIError:
    """测试朱雀API错误"""

    def test_creation(self):
        """测试创建朱雀API错误"""
        error = ZhuqueAPIError("朱雀API调用失败")
        assert str(error) == "朱雀API调用失败"

    def test_inheritance(self):
        """测试继承关系"""
        error = ZhuqueAPIError("错误")
        assert isinstance(error, NovelGenError)
        assert isinstance(error, Exception)

    def test_raise(self):
        """测试抛出朱雀API错误"""
        with pytest.raises(ZhuqueAPIError):
            raise ZhuqueAPIError("检测服务不可用")

    def test_inheritance_chain(self):
        """测试异常继承链"""
        error = ZhuqueAPIError("错误")
        assert isinstance(error, ZhuqueAPIError)
        assert isinstance(error, NovelGenError)
        assert isinstance(error, Exception)

    def test_exception_hierarchy(self):
        """测试异常层次结构"""
        errors = [
            NovelGenError("base"),
            ConfigError("config"),
            APIError("api"),
            APIRateLimitError("rate"),
            ContextError("context"),
            FileError("file"),
            ZhuqueAPIError("zhuque"),
        ]
        
        for error in errors:
            assert isinstance(error, Exception)
            assert isinstance(error, NovelGenError)
        
        assert isinstance(errors[1], ConfigError)
        assert isinstance(errors[2], APIError)
        assert isinstance(errors[3], APIRateLimitError)
        assert isinstance(errors[3], APIError)  # APIRateLimitError 也是 APIError
        assert isinstance(errors[4], ContextError)
        assert isinstance(errors[5], FileError)
        assert isinstance(errors[6], ZhuqueAPIError)