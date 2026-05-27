# 系统架构

## 架构概述

AI Novel Generator 采用分层架构设计，将系统职责清晰地分离为不同的层次，便于维护和扩展。系统主要由以下层次组成：

1. **CLI Layer** - 命令行接口层
2. **Generator Layer** - 生成器层
3. **Context Layer** - 上下文管理层
4. **API Layer** - API 交互层
5. **Utility Layer** - 工具层

## 系统架构图

```mermaid
graph TD
    A[CLI Entry Point] --> B[Command Parser]
    B --> C{Generation Mode}
    C -->|Continue| D[Continue Generator]
    C -->|Outline| E[Outline Generator]
    C -->|Custom| F[Custom Generator]
    C -->|Serial| G[Serial Generator]
    C -->|World Building| H1[World Generator]
    C -->|Character| H2[Character Generator]
    C -->|Plot| H3[Plot Generator]
    C -->|Review| H4[Review Analyzer]
    C -->|Detect| H5[Zhuque Detector]
    D --> I[Context Manager]
    E --> I
    F --> I
    G --> I
    I --> J[Claude API Client]
    J --> K[Response Processor]
    K --> L[Output Formatter]
    L --> M[File Writer]
    I --> N[Summary Generator]
    N --> I
    H4 --> J
    H5 --> P[Zhuque API Client]
    O[Config Manager] --> I
    O --> J
    O --> P
    Q[Logger] --> A
    Q --> J
    Q --> K
    Q --> M
    Q --> P

    subgraph "Core Components"
        I
        J
        K
    end

    subgraph "Generators"
        D
        E
        F
        G
        H1
        H2
        H3
    end

    subgraph "Analyzers"
        H4
        H5
    end

    subgraph "Utilities"
        O
        Q
    end
```

## 层次说明

### 1. CLI Layer（命令行接口层）

负责用户交互和命令行参数解析，将用户请求路由到相应的生成器或分析器。

**主要组件：**
- CLI Entry Point - 主程序入口
- Command Parser - 命令行参数解析器
- Generator Factory - 生成器工厂函数

### 2. Generator Layer（生成器层）

包含不同模式的内容生成逻辑，每个生成器负责特定的生成任务。

**主要组件：**
- Generator (抽象基类)
- Continue Generator - 续写模式生成器
- Outline Generator - 大纲模式生成器
- Custom Generator - 定制化模式生成器
- Serial Generator - 长篇连载模式生成器
- World Building Generator - 世界观生成器
- Character Generator - 人物设定生成器
- Plot Generator - 剧情设定生成器

### 3. Context Layer（上下文管理层）

管理生成过程中的上下文信息，确保长文本生成的连贯性和一致性。

**主要组件：**
- Context Manager - 上下文管理器
- Summary Generator - 摘要生成器
- Auto Detection Manager - 自动检测管理器

### 4. API Layer（API 交互层）

与外部 API 服务进行交互，包括 LLM API 和检测服务 API。

**主要组件：**
- Claude API Client - Claude API 客户端
- Zhuque API Client - 朱雀 AI API 客户端

### 5. Utility Layer（工具层）

提供配置管理、日志记录、错误处理等通用工具功能。

**主要组件：**
- Config Manager - 配置管理器
- Logger - 日志系统
- Exception Handler - 异常处理器

## 数据流

1. 用户通过命令行输入参数和提示词
2. CLI Layer 解析参数并创建相应的生成器
3. Generator Layer 构建提示词并调用 API Layer
4. API Layer 与外部服务交互获取生成内容
5. Context Layer 管理历史上下文和摘要
6. Output Formatter 格式化输出内容
7. File Writer 将内容写入文件或输出到控制台

## 核心特性

### 自动摘要策略

当上下文接近窗口限制时，系统自动将早期章节压缩为摘要，平衡历史信息保留和 token 使用效率。

### 自动检测机制

在长篇连载模式下，生成新章节后自动进行朱雀 AI 检测，评估内容的原创性。

### 自动重试逻辑

当 AI 生成概率超过阈值（默认 20%）时，系统自动重新生成内容，最多重试 3 次。

## 设计原则

1. **单一职责** - 每个组件只负责一个明确的功能
2. **开闭原则** - 对扩展开放，对修改关闭
3. **依赖倒置** - 依赖抽象而非具体实现
4. **接口隔离** - 使用小而专注的接口
5. **可测试性** - 所有组件都易于测试

---

**最后更新**: 2026-05-27