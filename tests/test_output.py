"""测试输出模块"""

import json
import tempfile
from unittest.mock import patch

import pytest

from novel_gen.output import OutputFormatter, FileWriter
from novel_gen.models import GenerationResult, DetectionResult


class TestOutputFormatter:
    """测试 OutputFormatter 类"""

    def test_format_txt(self):
        """测试格式化为 TXT 格式"""
        result = GenerationResult(
            content="这是生成的内容",
            mode="continue"
        )
        formatted = OutputFormatter.format(result, 'txt')
        assert formatted == "这是生成的内容"

    def test_format_json_basic(self):
        """测试格式化为 JSON 格式（基本字段）"""
        result = GenerationResult(
            content="这是生成的内容",
            mode="continue",
            timestamp="2024-01-01T00:00:00"
        )
        formatted = OutputFormatter.format(result, 'json')
        data = json.loads(formatted)
        assert data['mode'] == "continue"
        assert data['content'] == "这是生成的内容"
        assert data['timestamp'] == "2024-01-01T00:00:00"

    def test_format_json_with_chapter(self):
        """测试格式化为 JSON 格式（包含章节）"""
        result = GenerationResult(
            content="这是第一章的内容",
            mode="serial",
            chapter=1,
            timestamp="2024-01-01T00:00:00"
        )
        formatted = OutputFormatter.format(result, 'json')
        data = json.loads(formatted)
        assert data['chapter'] == 1
        assert data['mode'] == "serial"

    def test_format_json_with_usage(self):
        """测试格式化为 JSON 格式（包含使用信息）"""
        result = GenerationResult(
            content="这是生成的内容",
            mode="continue",
            usage={"input_tokens": 100, "output_tokens": 200}
        )
        formatted = OutputFormatter.format(result, 'json')
        data = json.loads(formatted)
        assert 'usage' in data
        assert data['usage']['input_tokens'] == 100
        assert data['usage']['output_tokens'] == 200

    def test_format_json_with_detection_result(self):
        """测试格式化为 JSON 格式（包含检测结果）"""
        detection_result = DetectionResult(
            originality_score=0.9,
            ai_probability=0.1,
            similarity_analysis="低相似度",
            report="测试报告"
        )
        result = GenerationResult(
            content="这是生成的内容",
            mode="continue",
            detection_result=detection_result
        )
        formatted = OutputFormatter.format(result, 'json')
        data = json.loads(formatted)
        assert 'detection_result' in data
        assert data['detection_result']['originality_score'] == 0.9
        assert data['detection_result']['ai_probability'] == 0.1

    def test_format_json_with_all_fields(self):
        """测试格式化为 JSON 格式（包含所有字段）"""
        detection_result = DetectionResult(
            originality_score=0.95,
            ai_probability=0.05,
            similarity_analysis="低相似度",
            report="测试报告"
        )
        result = GenerationResult(
            content="这是第一章的内容",
            mode="serial",
            chapter=1,
            usage={"input_tokens": 150, "output_tokens": 300},
            detection_result=detection_result,
            timestamp="2024-01-01T00:00:00"
        )
        formatted = OutputFormatter.format(result, 'json')
        data = json.loads(formatted)
        assert data['mode'] == "serial"
        assert data['content'] == "这是第一章的内容"
        assert data['chapter'] == 1
        assert data['usage']['input_tokens'] == 150
        assert data['detection_result']['originality_score'] == 0.95

    def test_format_invalid_format(self):
        """测试使用不支持的格式类型"""
        result = GenerationResult(
            content="测试内容",
            mode="continue"
        )
        with pytest.raises(ValueError) as exc_info:
            OutputFormatter.format(result, 'xml')
        assert "不支持的格式类型" in str(exc_info.value)


class TestFileWriter:
    """测试 FileWriter 类"""

    def test_write_new_file(self):
        """测试写入新文件"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            filepath = tmp.name

        try:
            FileWriter.write("测试内容", filepath)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            assert content == "测试内容"
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    def test_write_append_mode(self):
        """测试追加模式写入"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            filepath = tmp.name

        try:
            FileWriter.write("第一行内容", filepath)
            FileWriter.write("\n第二行内容", filepath, mode='a')
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            assert "第一行内容" in content
            assert "第二行内容" in content
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    def test_write_with_append_parameter(self):
        """测试使用 append 参数"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            filepath = tmp.name

        try:
            FileWriter.write("第一行内容", filepath)
            FileWriter.write("\n第二行内容", filepath, append=True)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            assert "第一行内容" in content
            assert "第二行内容" in content
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    def test_write_chinese_content(self):
        """测试写入中文内容"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            filepath = tmp.name

        try:
            FileWriter.write("这是中文内容", filepath)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            assert content == "这是中文内容"
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    def test_write_overwrite_existing_file(self):
        """测试覆盖已存在的文件"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            filepath = tmp.name

        try:
            FileWriter.write("原始内容", filepath)
            FileWriter.write("新内容", filepath)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            assert content == "新内容"
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    def test_write_invalid_mode(self):
        """测试使用无效的写入模式"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            filepath = tmp.name

        try:
            with pytest.raises(ValueError) as exc_info:
                FileWriter.write("测试内容", filepath, mode='x')
            assert "不支持的写入模式" in str(exc_info.value)
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    def test_check_overwrite_file_not_exists(self):
        """测试检查不存在的文件"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            filepath = tmp.name

        try:
            # 先删除文件
            import os
            os.remove(filepath)

            result = FileWriter.check_overwrite(filepath)
            assert result is True
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)

    @patch('builtins.input')
    def test_check_overwrite_confirm_yes(self, mock_input):
        """测试确认覆盖文件"""
        mock_input.return_value = 'y'
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            filepath = tmp.name

        try:
            result = FileWriter.check_overwrite(filepath)
            assert result is True
            mock_input.assert_called_once()
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    @patch('builtins.input')
    def test_check_overwrite_confirm_no(self, mock_input):
        """测试取消覆盖文件"""
        mock_input.return_value = 'n'
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            filepath = tmp.name

        try:
            result = FileWriter.check_overwrite(filepath)
            assert result is False
            mock_input.assert_called_once()
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)

    @patch('builtins.input')
    def test_check_overwrite_confirm_uppercase_yes(self, mock_input):
        """测试确认覆盖文件（大写 Y）"""
        mock_input.return_value = 'Y'
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as tmp:
            filepath = tmp.name

        try:
            result = FileWriter.check_overwrite(filepath)
            assert result is True
        finally:
            import os
            if os.path.exists(filepath):
                os.remove(filepath)