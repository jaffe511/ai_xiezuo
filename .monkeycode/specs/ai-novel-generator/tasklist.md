# 需求实施计划

- [x] 1. 设置项目结构和依赖
  - 创建 Python 项目目录结构（novel_gen/、tests/、docs/）
  - 创建 requirements.txt 文件，定义项目依赖（anthropic、pyyaml、requests）
  - 创建 pyproject.toml 或 setup.py 配置项目元数据
  - 创建 .gitignore 文件，排除 Python 临时文件和虚拟环境

- [x] 2. 实现核心数据模型
  - [x] 2.1 创建 GenerationResult 数据类
    - 在 novel_gen/models.py 中实现 GenerationResult dataclass
    - 包含 content、mode、chapter、timestamp、usage 字段
    - 参考 design.md 第 410-420 行的接口定义

  - [x] 2.2 创建 Chapter 数据类
    - 在 novel_gen/models.py 中实现 Chapter dataclass
    - 包含 number、content、tokens 字段
    - 参考 design.md 第 434-438 行的接口定义

  - [x] 2.3 创建 Context 数据类
    - 在 novel_gen/models.py 中实现 Context dataclass
    - 包含 summaries 和 history 字段列表
    - 参考 design.md 第 425-429 行的接口定义

  - [x] 2.4 创建 ClaudeResponse 数据类
    - 在 novel_gen/models.py 中实现 ClaudeResponse dataclass
    - 包含 text 和 usage 字段
    - 参考 design.md 第 444-447 行的接口定义

  - [x] 2.5 创建 DetectionResult 数据类
    - 在 novel_gen/models.py 中实现 DetectionResult dataclass
    - 包含 originality_score、ai_probability、similarity_analysis、report 字段
    - 参考 design.md 中 DetectionResult 的接口定义

  - [x] 2.6 更新 GenerationResult 数据类
    - 在 novel_gen/models.py 中为 GenerationResult 添加 detection_result 字段
    - 字段类型为 Optional[DetectionResult]
    - 参考 design.md 中更新后的 GenerationResult 接口定义

  - [x] 2.7 为数据模型编写单元测试
    - 在 tests/test_models.py 中测试各数据类的实例化和字段访问
    - 测试 GenerationResult 的默认值生成（timestamp）
    - 测试 Chapter、Context 的列表字段初始化

- [x] 3. 实现异常处理体系
  - 创建 novel_gen/exceptions.py 文件
  - 实现 NovelGenError 基础异常类
  - 实现 ConfigError、APIError、APIRateLimitError、ContextError、FileError、ZhuqueAPIError 子类
  - 参考 design.md 第 795-821 行的错误类型定义

- [x] 4. 实现 Claude API 客户端
  - [x] 4.1 创建 ClaudeAPIClient 类
    - 在 novel_gen/api_client.py 中实现 ClaudeAPIClient 类
    - 实现 __init__ 方法，初始化 API 密钥和模型
    - 使用 anthropic 库创建客户端实例
    - 参考 design.md 第 294-298 行的接口定义

  - [x] 4.2 实现 generate 方法
    - 实现 generate 方法，调用 Claude Messages API
    - 支持 max_tokens 和 temperature 参数
    - 捕获 RateLimitError 并转换为 APIRateLimitError
    - 捕获通用 APIError 并转换为自定义 APIError
    - 返回 ClaudeResponse 对象
    - 参考 design.md 第 300-313 行的接口定义

  - [x] 4.3 实现 API 重试逻辑
    - 在 generate 方法中添加重试装饰器
    - 实现指数退避策略（最多重试 3 次）
    - 记录重试次数到日志

  - [x] 4.4 为 API 客户端编写单元测试
    - 使用 Mock 对象模拟 anthropic 客户端
    - 测试正常 API 调用流程
    - 测试 RateLimitError 异常转换
    - 测试重试逻辑（通过 mock 多次失败）

- [x] 5. 实现配置管理器
  - [x] 5.1 创建 ConfigManager 类
    - 在 novel_gen/config.py 中实现 ConfigManager 类
    - 实现 __init__ 方法，加载配置文件或使用默认配置
    - 实现 _get_default_config_path 方法，返回 ~/.novel-gen/config.yaml
    - 参考 design.md 第 324-332 行的接口定义

  - [x] 5.2 实现配置加载逻辑
    - 实现 _load_config 方法，从 YAML 文件加载配置
    - 实现 _get_default_config 方法，提供默认配置字典
    - 默认配置包含 api_key、model、max_tokens、temperature、context_window
    - 优先使用环境变量 ANTHROPIC_API_KEY
    - 参考 design.md 第 334-349 行的接口定义

  - [x] 5.3 实现 get 方法
    - 实现 get 方法，获取指定配置项
    - 支持默认值参数

  - [x] 5.4 为配置管理器编写单元测试
    - 测试默认配置加载
    - 测试环境变量优先级
    - 测试配置文件读取（创建临时 YAML 文件）
    - 验证正确性属性：配置文件中的 API 密钥必须非空

- [x] 6. 实现上下文管理器
  - [x] 6.1 创建 ContextManager 类
    - 在 novel_gen/context.py 中实现 ContextManager 类
    - 实现 __init__ 方法，初始化 max_tokens、history、summaries
    - 参考 design.md 第 233-237 行的接口定义

  - [x] 6.2 实现内容管理方法
    - 实现 add_content 方法，添加新章节到历史
    - 实现 _count_tokens 私有方法，估算文本 token 数量
    - 参考 design.md 第 239-242 行的接口定义

  - [x] 6.3 实现上下文获取方法
    - 实现 get_context 方法，组装摘要和最近章节
    - 保留最近 3 章的完整内容
    - 摘要和章节之间用换行分隔
    - 参考 design.md 第 244-251 行的接口定义

  - [x] 6.4 实现自动摘要触发逻辑
    - 实现 summarize_if_needed 方法
    - 实现 _total_tokens 私有方法，计算总 token 数
    - 当总 token 超过 max_tokens * 0.8 时触发摘要
    - 参考 design.md 第 253-256 行的接口定义

  - [x] 6.5 实现章节摘要方法
    - 实现 _summarize_early_chapters 方法
    - 对早期章节内容调用 Claude API 进行摘要
    - 保留最近 3 章，将早期章节替换为摘要
    - 参考 design.md 第 258-267 行的接口定义

  - [x] 6.6 实现上下文持久化方法
    - 实现 save_to_file 方法，将上下文保存为 JSON
    - 实现 load_from_file 方法，从 JSON 加载上下文
    - 使用 UTF-8 编码
    - 参考 design.md 第 269-283 行的接口定义

  - [x] 6.7 为上下文管理器编写单元测试
    - 测试内容添加和获取
    - 测试自动摘要触发条件（模拟 token 计数）
    - 测试上下文文件读写（创建临时文件）
    - 验证正确性属性 1：上下文一致性，get_context() 必须返回非空内容
    - 验证正确性属性 2：Token 限制遵守，_total_tokens() <= max_tokens

- [ ] 7. 检查点 - 确保所有测试通过
  - 确保所有测试通过，如有疑问请询问用户

- [ ] 8. 实现生成器基类和具体生成器
  - [ ] 8.1 创建 Generator 抽象基类
    - 在 novel_gen/generators.py 中实现 Generator 抽象类
    - 定义 generate 和 build_prompt 抽象方法
    - 实现 __init__ 方法，接收 ClaudeAPIClient 实例
    - 参考 design.md 第 114-123 行的接口定义

  - [ ] 8.2 实现 ContinueGenerator
    - 继承 Generator 类，实现 ContinueGenerator
    - 实现 build_prompt 方法，构建续写提示词
    - 实现 generate 方法，调用 API 生成续写内容
    - 参考 design.md 第 134-142 行的接口定义

  - [ ] 8.3 实现 OutlineGenerator
    - 继承 Generator 类，实现 OutlineGenerator
    - 实现 build_prompt 方法，支持章节数量参数
    - 实现 generate 方法，生成大纲内容
    - 参考 design.md 第 152-160 行的接口定义

  - [ ] 8.4 实现 CustomGenerator
    - 继承 Generator 类，实现 CustomGenerator
    - 实现 build_prompt 方法，支持风格、角色、背景参数
    - 实现 generate 方法，生成定制化内容
    - 参考 design.md 第 172-189 行的接口定义

  - [ ] 8.5 实现 SerialGenerator
    - 继承 Generator 类，实现 SerialGenerator
    - 实现 __init__ 方法，接收 ContextManager 和可选的 AutoDetectionManager 实例
    - 实现 build_prompt 方法，包含历史上下文和章节编号
    - 实现 generate 方法，实现自动重试逻辑
    - 在每次生成后调用 AutoDetectionManager 进行检测
    - 如果 AI 生成概率超过阈值，自动重新生成（最多重试 3 次）
    - 记录每次生成的 AI 生成概率和重试次数到日志
    - 达到重试上限后，保存最后一次生成的内容并显示警告
    - 支持通过 CLI 参数配置阈值和重试次数
    - 在输出中显示最终的检测状态和重试信息
    - 参考 design.md 中更新后的 SerialGenerator 接口定义

  - [ ] 8.6 实现 WorldBuildingGenerator
    - 继承 Generator 类，实现 WorldBuildingGenerator
    - 实现 build_prompt 方法，支持世界观类型参数
    - 实现 generate 方法，生成世界观设定
    - 参考 design.md 中 World Building Generator 的接口定义

  - [ ] 8.7 实现 CharacterGenerator
    - 继承 Generator 类，实现 CharacterGenerator
    - 实现 build_prompt 方法，支持角色定位参数
    - 实现 generate 方法，生成人物设定
    - 参考 design.md 中 Character Generator 的接口定义

  - [ ] 8.8 实现 PlotGenerator
    - 继承 Generator 类，实现 PlotGenerator
    - 实现 build_prompt 方法，支持故事类型参数
    - 实现 generate 方法，生成剧情设定
    - 参考 design.md 中 Plot Generator 的接口定义

  - [ ] 8.9 为生成器编写单元测试
    - 测试各生成器的 build_prompt 方法构建的提示词格式
    - 使用 Mock 测试 generate 方法的 API 调用
    - 测试 SerialGenerator 的上下文更新逻辑
    - 测试 SerialGenerator 的自动重试逻辑（模拟检测失败场景）
    - 测试 SerialGenerator 的重试上限处理
    - 测试 SerialGenerator 的日志记录功能

- [ ] 9. 实现审稿和检测功能
  - [ ] 9.1 创建 ReviewResult 数据模型
    - 在 novel_gen/models.py 中添加 ReviewResult dataclass
    - 包含问题列表、严重程度分布、总体评分等字段

  - [ ] 9.2 实现 ReviewAnalyzer 类
    - 在 novel_gen/review.py 中实现 ReviewAnalyzer 类
    - 实现 analyze 方法，分析文本并返回审稿结果
    - 实现 _build_review_prompt 方法，构建审稿提示词
    - 实现 _parse_review_response 方法，解析审稿响应
    - 参考 design.md 中 Review Analyzer 的接口定义

  - [ ] 9.3 实现 ZhuqueDetector 类
    - 在 novel_gen/zhuque.py 中实现 ZhuqueDetector 类
    - 实现 detect 方法，调用朱雀 AI API 检测文本
    - 实现 _call_zhuque_api 方法，调用朱雀 AI API
    - 实现 _generate_report 方法，生成检测报告
    - 参考 design.md 中 Zhuque AI Detector 的接口定义

  - [ ] 9.4 添加朱雀 AI 相关异常
    - 在 novel_gen/exceptions.py 中添加 ZhuqueAPIError 异常类

  - [ ] 9.5 实现 AutoDetectionManager 类
    - 在 novel_gen/auto_detection.py 中实现 AutoDetectionManager 类
    - 实现 detect_chapter_async 方法，异步检测章节内容并记录 AI 生成概率
    - 实现 should_regenerate 方法，判断是否需要重新生成
    - 实现 set_enabled 方法，启用或禁用自动检测
    - 实现 set_threshold 方法，设置 AI 生成概率阈值（默认 0.2 即 20%）
    - 实现 set_max_retries 方法，设置最大重试次数（默认 3 次）
    - 实现 append_detection_to_output 方法，将检测结果和重试信息附加到输出
    - 在输出中显示重试次数和检测状态
    - 参考 design.md 中更新后的 Auto Detection Manager 接口定义

  - [ ] 9.6 为审稿和检测功能编写单元测试
    - 测试 ReviewAnalyzer 的分析逻辑（使用 Mock API）
    - 测试 ZhuqueDetector 的检测功能（使用 Mock API）
    - 测试 AutoDetectionManager 的检测和重试判断逻辑
    - 测试 should_regenerate 方法的阈值判断
    - 测试 append_detection_to_output 方法的格式化输出
    - 测试异常处理和错误传播

- [ ] 10. 检查点 - 确保所有测试通过
  - 确保所有测试通过，如有疑问请询问用户

- [ ] 11. 实现输出格式化和文件写入
  - [ ] 11.1 创建 OutputFormatter 类
    - 在 novel_gen/output.py 中实现 OutputFormatter 类
    - 实现 format 静态方法，支持 txt 和 json 格式
    - json 格式包含 mode、content、chapter、timestamp 字段
    - 参考 design.md 第 364-378 行的接口定义

  - [ ] 11.2 创建 FileWriter 类
    - 实现 write 静态方法，写入内容到文件
    - 使用 UTF-8 编码，支持追加模式
    - 实现 check_overwrite 静态方法，检查文件是否存在并确认
    - 参考 design.md 第 389-403 行的接口定义

  - [ ] 11.3 为输出模块编写单元测试
    - 测试 OutputFormatter 的 txt 和 json 格式输出
    - 测试 FileWriter 的文件写入（使用临时文件）
    - 测试 check_overwrite 的用户交互（mock input）
    - 验证正确性属性 5：文件编码一致性，写入文件使用 UTF-8

- [ ] 12. 实现命令行接口
  - [ ] 12.1 创建参数解析器
    - 在 novel_gen/cli.py 中实现 create_argument_parser 函数
    - 定义 --mode 参数（choices: continue, outline, custom, serial, world-building, character, plot, review, detect）
    - 定义 --prompt、--output、--config、--verbose、--input 参数
    - 为 serial 模式添加 --chapter、--context-file 参数
    - 为 serial 模式添加 --skip-detect 参数（跳过自动检测）
    - 为 serial 模式添加 --detect-threshold 参数（设置 AI 生成概率阈值，默认 0.2 即 20%）
    - 为 serial 模式添加 --max-retry 参数（设置最大重试次数，默认 3 次）
    - 为 outline 模式添加 --chapters 参数
    - 为 custom 模式添加 --style、--characters、--background 参数
    - 为 world-building 模式添加 --world-type 参数
    - 为 character 模式添加 --role 参数
    - 为 plot 模式添加 --story-type 参数
    - 为 review 模式添加 --focus-areas 参数
    - 为 detect 模式添加 --batch 参数（支持批量检测）
    - 参考 design.md 中 CLI 相关的接口定义

  - [ ] 12.2 创建生成器工厂函数
    - 实现 create_generator 函数，根据 mode 参数返回对应生成器或分析器实例
    - 对于 review 和 detect 模式，返回 ReviewAnalyzer 或 ZhuqueDetector 实例
    - 对于 serial 模式，初始化 AutoDetectionManager 并传入 SerialGenerator
    - 根据 config 初始化 ContextManager
    - 初始化所有必需的依赖项

  - [ ] 12.3 为 CLI 编写单元测试
    - 测试参数解析正确性
    - 测试不同模式的参数组合
    - 测试无效参数的错误处理

- [ ] 13. 实现日志系统
  - [ ] 13.1 设置日志配置
    - 在 novel_gen/logging_config.py 中实现 setup_logger 函数
    - 根据 verbose 参数设置日志级别（INFO 或 DEBUG）
    - 配置日志格式，包含时间戳、级别、消息
    - 将日志输出到控制台和文件（可选）

  - [ ] 13.2 实现错误处理函数
    - 实现 handle_error 函数，统一处理异常
    - 根据异常类型显示不同的错误信息
    - 记录详细的错误堆栈到日志

  - [ ] 13.3 为日志系统编写单元测试
    - 测试日志级别设置
    - 测试错误处理函数的输出

- [ ] 14. 检查点 - 确保所有测试通过
  - 确保所有测试通过，如有疑问请询问用户

- [ ] 15. 实现主程序入口
  - [ ] 15.1 创建 main 函数
    - 在 novel_gen/__main__.py 中实现 main 函数
    - 调用参数解析器获取命令行参数
    - 设置日志系统
    - 加载配置
    - 根据 mode 调用相应的生成器或分析器
    - 对于 review 和 detect 模式，读取输入文件内容
    - 调用输出模块格式化和写入结果
    - 使用 try-except 捕获所有异常并调用 handle_error
    - 参考 design.md 中 CLI Entry Point 的接口定义

  - [ ] 15.2 实现进度提示
    - 在生成过程中显示进度信息
    - 例如"正在生成内容..."、"生成完成"、"正在审稿..."、"检测完成"、"正在检测章节..."
    - 对于重试场景，显示"第 X 次重新生成..."
    - 检测完成后显示 AI 生成概率
    - 重试成功后显示"✓ 通过检测（AI 生成概率：X%）"
    - 达到重试上限后显示"✗ 未通过检测（达到重试上限）"

  - [ ] 15.3 实现输出结果函数
    - 实现 output_result 函数
    - 根据 --output 参数决定输出到文件或控制台
    - 如果文件存在，调用 check_overwrite 确认
    - 支持审稿结果和检测报告的格式化输出
    - 支持带检测结果的章节输出

  - [ ] 15.4 配置命令行入口点
    - 在 pyproject.toml 或 setup.py 中配置 console_scripts
    - 设置 novel-gen 命令指向 novel_gen.__main__:main

  - [ ] 15.5 为主程序编写集成测试
    - 测试完整的命令行工作流（使用 subprocess）
    - 测试各模式的端到端功能
    - 测试审稿和检测功能
    - 测试长篇连载自动检测功能
    - 测试错误场景的处理

- [ ] 16. 创建配置文件模板
  - 创建 config.yaml.example 文件
  - 包含所有配置项的示例和注释
  - 添加朱雀 AI API 密钥配置项
  - 添加自动检测相关配置项
  - 放在项目根目录或 docs/ 目录

- [ ] 17. 创建项目文档
  - [ ] 17.1 编写 README.md
    - 包含项目简介、安装说明、使用示例
    - 说明配置文件的设置方法
    - 列出所有命令行参数
    - 添加长篇连载自动检测功能说明

  - [ ] 17.2 编写 CONTRIBUTING.md
    - 说明开发环境设置
    - 说明测试运行方法
    - 说明代码风格要求

- [ ] 18. 检查点 - 确保所有测试通过
  - 确保所有测试通过，如有疑问请询问用户