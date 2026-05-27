# Requirements Document

## Introduction

AI 小说生成系统是一个命令行工具，能够利用大语言模型 API 自动生成小说内容。该系统支持多种生成模式，包括从开头续写、生成大纲、定制化生成以及长篇连载功能，为作者提供创作辅助和灵感启发。

## Glossary

- **AI Novel Generator**: 本系统，一个基于大语言模型 API 的小说生成命令行工具
- **User**: 使用本系统的作者或创作者
- **Prompt**: 用户提供的文本输入，包括故事开头、大纲、角色描述等
- **Claude API**: Anthropic Claude 大语言模型应用程序编程接口
- **Generation Mode**: 生成模式，包括续写、大纲生成、定制化生成、世界观生成、人物设定、剧情设定、自动审稿、AI 检测等
- **Context Window**: Claude 模型能够处理的最大文本长度（Claude 3.5 Sonnet: 200K tokens）
- **Serialization**: 将数据转换为可存储或传输的格式
- **Parser**: 解析器，将文本数据转换为程序内部数据结构
- **Summary**: 对早期章节内容的压缩描述，用于节省上下文窗口空间
- **世界观**: 故事发生的背景设定，包括时代、地理、社会制度、魔法/科技系统等
- **人物设定**: 角色的详细描述，包括外貌、性格、背景、能力、关系等
- **剧情设定**: 故事的主要情节线索、冲突、转折点等规划
- **自动审稿**: 对生成的文本进行语法、逻辑、连贯性等方面的检查和修改建议
- **朱雀 AI 检测**: 使用朱雀 AI 服务检测文本的原创性和 AI 生成特征

## Technical Decisions

### LLM Provider
- **Primary Provider**: Anthropic Claude API
- **Supported Models**: Claude 3.5 Sonnet, Claude 3 Opus, Claude 3 Haiku
- **Rationale**: Claude 在长文本理解、创意写作和上下文保持方面表现优异

### Storage Format
- **Primary Format**: Plain Text (.txt)
- **Encoding**: UTF-8
- **Rationale**: 简单、通用、易于编辑和版本控制

### Context Management Strategy
- **Strategy**: Automatic Summarization
- **Implementation**: 当上下文接近窗口限制时，自动将早期章节压缩为摘要
- **Rationale**: 平衡历史信息保留和 token 使用效率

## Requirements

### Requirement 1: 基础命令行界面

**User Story:** AS 作者，我 want 通过命令行界面使用小说生成工具，so that 我能够快速高效地生成小说内容。

#### Acceptance Criteria

1. WHEN 用户执行 `novel-gen --help` 命令，the system SHALL 显示所有可用的命令选项和使用说明
2. WHEN 用户执行 `novel-gen generate --prompt <文本>` 命令，the system SHALL 根据提示词生成小说内容
3. WHEN 用户执行命令时缺少必需参数，the system SHALL 显示错误信息并提示正确的参数格式
4. IF 用户提供了无效的参数，the system SHALL 返回非零退出码并显示详细的错误信息
5. WHILE 命令正在执行生成任务，the system SHALL 显示进度提示信息

### Requirement 2: 从开头续写模式

**User Story:** AS 作者，我 want 提供故事开头后自动续写后续内容，so that 我能够快速展开故事情节。

#### Acceptance Criteria

1. WHEN 用户使用 `--mode continue --prompt <故事开头>` 参数，the system SHALL 基于故事开头续写后续内容
2. WHILE 生成续写内容时，the system SHALL 保持与用户提供的开头风格和语调一致
3. WHEN 生成的续写内容超过用户指定的长度限制，the system SHALL 在合适的情节节点结束或分段输出
4. IF 用户指定的故事开头超过 LLM 的上下文窗口限制，the system SHALL 提示用户缩短开头文本或使用更大的上下文模型
5. WHERE 用户提供了续写长度参数，the system SHALL 生成接近该长度的内容

### Requirement 3: 生成大纲模式

**User Story:** AS 作者，I want 根据主题或初始想法生成详细的故事大纲，so that 我能够规划整个故事结构。

#### Acceptance Criteria

1. WHEN 用户使用 `--mode outline --prompt <主题或构思>` 参数，the system SHALL 生成包含章节结构的故事大纲
2. WHILE 生成大纲时，the system SHALL 包含主要角色、关键情节转折点和故事线
3. WHEN 用户指定大纲的章节数量，the system SHALL 生成对应数量的章节规划
4. WHERE 大纲包含角色信息，the system SHALL 提供角色的基本设定和角色关系
5. IF 主题描述过于简短，the system SHALL 使用默认的大纲模板结构

### Requirement 4: 定制化生成模式

**User Story:** AS 作者，I want 指定角色、背景、风格等参数来生成符合特定要求的内容，so that 我能够控制故事的方向和质量。

#### Acceptance Criteria

1. WHEN 用户使用 `--mode custom` 并提供角色描述、背景设定、风格等参数，the system SHALL 根据这些参数生成内容
2. WHILE 生成定制化内容时，the system SHALL 确保所有指定的约束条件都被满足
3. WHEN 用户提供了多个角色的描述，the system SHALL 在生成内容时保持角色一致性
4. IF 用户提供的风格参数与提示词内容冲突，the system SHALL 优先遵循风格参数
5. WHERE 用户指定了特定的时间段或历史背景，the system SHALL 生成符合该背景的内容

### Requirement 5: 长篇连载模式

**User Story:** AS 作者，I want 在长篇小说创作中保持情节连贯性和角色一致性，so that 我能够持续生成高质量的长篇内容。

#### Acceptance Criteria

1. WHEN 用户使用 `--mode serial` 参数，the system SHALL 维护故事上下文以支持长篇连载
2. WHILE 生成新章节时，the system SHALL 考虑之前章节的情节发展和角色状态
3. WHEN 用户提供了已存在的章节文件，the system SHALL 读取并整合这些内容到上下文中
4. IF 故事上下文超过 LLM 的上下文窗口限制，the system SHALL 使用摘要技术压缩早期章节信息
5. WHERE 用户指定了章节编号，the system SHALL 在生成的章节标题中包含该编号

### Requirement 6: LLM API 集成

**User Story:** AS 作者，I want 使用不同的 LLM API 服务，so that 我能够根据需求和预算选择合适的服务提供商。

#### Acceptance Criteria

1. WHEN 用户配置了 API 密钥和端点，the system SHALL 向指定的 LLM API 发送请求
2. WHILE 处理 API 响应时，the system SHALL 正确解析返回的文本内容
3. WHEN API 调用失败，the system SHALL 显示详细的错误信息并建议解决方案
4. IF API 速率限制被触发，the system SHALL 自动重试请求或在达到重试上限后提示用户
5. WHERE 用户未配置 API 密钥，the system SHALL 提示用户提供配置文件或环境变量

### Requirement 7: 输出格式化和持久化

**User Story:** AS 作者，I want 将生成的内容保存为结构化的文件格式，so that 我能够方便地管理和编辑小说内容。

#### Acceptance Criteria

1. WHEN 用户指定了输出文件路径，the system SHALL 将生成的内容保存到指定文件
2. WHILE 写入文件时，the system SHALL 确保文件编码为 UTF-8 以支持中文和特殊字符
3. WHEN 用户未指定输出文件，the system SHALL 将内容输出到标准输出
4. IF 输出文件已存在，the system SHALL 提示用户是否覆盖或使用追加模式
5. WHERE 用户选择了 JSON 格式输出，the system SHALL 将生成内容和元数据序列化为 JSON 格式

### Requirement 8: 配置管理

**User Story:** AS 作者，I want 通过配置文件管理 API 密钥、默认参数和偏好设置，so that 我不需要每次都手动输入这些信息。

#### Acceptance Criteria

1. WHEN 配置文件存在于默认位置，the system SHALL 自动读取配置文件中的设置
2. WHILE 解析配置文件时，the system SHALL 验证所有必需的配置项是否完整
3. WHEN 配置文件包含无效值，the system SHALL 显示警告信息并使用默认值
4. IF 配置文件缺失，the system SHALL 使用内置的默认配置
5. WHERE 用户修改了配置文件，the system SHALL 在下次运行时重新加载新配置

### Requirement 9: 上下文管理（Parser/Serializer）

**User Story:** AS 系统，I want 高效管理 LLM 的上下文窗口，so that 我能够在长篇生成中保持历史信息的同时控制 token 使用量。

#### Acceptance Criteria

1. WHEN 用户提供了历史章节内容，the system SHALL 解析这些内容并提取关键信息
2. WHILE 管理上下文时，the system SHALL 计算每个部分的 token 数量以确保不超过限制
3. WHEN 上下文即将超过限制，the system SHALL 生成早期内容的摘要以节省空间
4. IF 上下文摘要丢失关键信息，the system SHALL 保留完整版本的引用以便需要时恢复
5. WHERE 用户导出上下文状态，the system SHALL 将其序列化为可读的格式（JSON 或 YAML）

### Requirement 10: 错误处理和日志记录

**User Story:** AS 作者，I want 在发生错误时能够了解问题原因，so that 我能够快速解决问题并继续工作。

#### Acceptance Criteria

1. WHEN 系统发生可恢复的错误，the system SHALL 显示清晰的错误消息和恢复建议
2. WHEN 系统发生不可恢复的错误，the system SHALL 记录详细的错误日志并返回有意义的错误代码
3. WHILE 执行命令时，the system SHALL 记录关键操作和 API 调用到日志文件
4. IF 日志文件超过指定大小限制，the system SHALL 执行日志轮转
5. WHERE 用户启用了调试模式，the system SHALL 记录详细的调试信息包括 API 请求和响应

### Requirement 11: 世界观生成模式

**User Story:** AS 作者，I want 自动生成故事的世界观设定，so that 我能够建立完整的故事背景体系。

#### Acceptance Criteria

1. WHEN 用户使用 `--mode world-building --prompt <主题或构思>` 参数，the system SHALL 生成完整的世界观设定
2. WHILE 生成世界观时，the system SHALL 包含时代背景、地理环境、社会制度、魔法/科技系统、种族/势力等要素
3. WHEN 用户指定了世界观类型（如奇幻、科幻、都市），the system SHALL 生成符合该类型特征的设定
4. IF 主题描述过于简短，the system SHALL 询问用户更多细节或使用默认模板生成
5. WHERE 用户提供了已有的世界观片段，the system SHALL 基于这些片段进行扩展和完善

### Requirement 12: 人物设定生成模式

**User Story:** AS 作者，I want 自动生成角色的详细设定，so that 我能够快速创建丰富立体的角色形象。

#### Acceptance Criteria

1. WHEN 用户使用 `--mode character --prompt <角色名称或描述>` 参数，the system SHALL 生成详细的人物设定
2. WHILE 生成人物设定时，the system SHALL 包含外貌特征、性格特点、背景故事、能力/技能、角色关系等信息
3. WHEN 用户指定了角色的定位（主角、反派、配角），the system SHALL 生成符合该定位特征的设定
4. IF 用户提供了世界观信息，the system SHALL 确保角色设定与世界观保持一致
5. WHERE 用户需要生成多个角色，the system SHALL 支持批量生成或交互式逐个生成

### Requirement 13: 剧情设定生成模式

**User Story:** AS 作者，I want 自动生成故事的主要剧情设定，so that 我能够规划故事的冲突、转折和发展方向。

#### Acceptance Criteria

1. WHEN 用户使用 `--mode plot --prompt <故事构思>` 参数，the system SHALL 生成详细的剧情设定
2. WHILE 生成剧情设定时，the system SHALL 包含主要冲突、情节转折点、角色发展弧线、故事结局等要素
3. WHEN 用户指定了故事类型（如冒险、悬疑、爱情），the system SHALL 生成符合该类型特征的剧情结构
4. IF 用户提供了人物设定，the system SHALL 基于角色特征设计相关的剧情发展
5. WHERE 用户需要生成多章节的剧情规划，the system SHALL 生成章节级别的情节大纲

### Requirement 14: 自动审稿功能

**User Story:** AS 作者，I want 对生成的文本进行自动审稿，so that 我能够发现并修正语法、逻辑和连贯性问题。

#### Acceptance Criteria

1. WHEN 用户使用 `--mode review --input <文本文件>` 参数，the system SHALL 对文本进行全面的审稿检查
2. WHILE 执行审稿时，the system SHALL 检查语法错误、标点使用、段落结构、逻辑连贯性、用词准确性等方面
3. WHEN 发现问题，the system SHALL 提供具体的问题位置、问题描述和修改建议
4. IF 文本中存在多个问题，the system SHALL 按照严重程度和类型分类显示问题列表
5. WHERE 用户指定了审稿侧重点（如语法、逻辑、风格），the system SHALL 重点检查指定方面

### Requirement 15: 朱雀 AI 检测功能

**User Story:** AS 作者，I want 使用朱雀 AI 检测文本的原创性和 AI 生成特征，so that 我能够了解文本的创作来源和独特性。

#### Acceptance Criteria

1. WHEN 用户使用 `--mode detect --input <文本文件>` 参数，the system SHALL 调用朱雀 AI 服务对文本进行检测
2. WHILE 执行检测时，the system SHALL 提供原创性评分、AI 生成概率、相似度分析等指标
3. WHEN 检测完成，the system SHALL 生成详细的检测报告，包含各项指标和分析结果
4. IF 朱雀 API 调用失败，the system SHALL 显示错误信息并提供重试选项
5. WHERE 用户需要批量检测多个文件，the system SHALL 支持批量检测并生成汇总报告

### Requirement 16: 长篇连载自动检测

**User Story:** AS 作者，I want 在长篇连载模式下生成新章节后自动进行朱雀 AI 检测，so that 我能够实时了解每个章节的原创性质量和 AI 生成特征。

#### Acceptance Criteria

1. WHEN 用户在长篇连载模式下生成新章节，the system SHALL 在生成完成后自动对该章节内容进行朱雀 AI 检测
2. WHILE 执行自动检测时，the system SHALL 在后台调用朱雀 API，不阻塞主要生成流程
3. WHEN 检测完成且 AI 生成概率高于 20%，the system SHALL 自动重新生成该章节内容
4. WHILE 重新生成过程中，the system SHALL 最多重试 3 次，直到 AI 生成概率低于 20% 或达到重试上限
5. WHEN 达到重试上限仍未通过检测，the system SHALL 显示警告信息并保存最后一次生成的内容
6. WHERE 用户指定了 `--skip-detect` 参数，the system SHALL 跳过自动检测步骤
7. WHERE 用户指定了 `--detect-threshold <阈值>` 参数，the system SHALL 使用自定义阈值替代默认的 20%
8. WHERE 用户指定了 `--max-retry <次数>` 参数，the system SHALL 使用自定义重试次数替代默认的 3 次
9. WHILE 执行重试时，the system SHALL 记录每次生成的 AI 生成概率和重试次数到日志
10. WHERE 重新生成成功，the system SHALL 显示最终的 AI 生成概率和重试次数