"""生成器模块

包含所有内容生成器的实现
"""

import argparse
from abc import ABC, abstractmethod
from typing import Optional

from novel_gen.api_client import ClaudeAPIClient
from novel_gen.models import Context, GenerationResult


class Generator(ABC):
    """所有生成器的基类

    定义生成器的通用接口
    """

    def __init__(self, api_client: ClaudeAPIClient):
        """初始化生成器

        Args:
            api_client: Claude API 客户端
        """
        self.api_client = api_client

    @abstractmethod
    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成内容的核心方法

        Args:
            args: 命令行参数

        Returns:
            生成结果
        """
        pass

    @abstractmethod
    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建发送给 Claude 的提示词

        Args:
            args: 命令行参数
            context: 上下文对象

        Returns:
            构建的提示词
        """
        pass


class ContinueGenerator(Generator):
    """从开头续写模式生成器"""

    # 续写专用专业模板
    CONTINUE_TEMPLATE = """【创作要求】
你是资深网文作者，擅长续写和情节推进。请按照以下要求续写故事：

1. **叙事驱动**：用动作和细节推动情节，避免空洞的心理描写
2. **节奏把控**：保持原作的节奏和语调，避免突兀的风格变化
3. **信息密度**：高密度信息输出，每句话都承载情节或人物信息
4. **对话质量**：对话≥40%，每句对话都承担信息或推动关系
5. **语言克制**：少用形容词，多用动词；避免AI腔和模板化表达
6. **场景细节**：运用五感（声音、温度、触感、气味、光线）增强画面感
7. **段落短小**：移动端友好，每段不超过两个句号
8. **结尾处理**：不做展望式总结，如需留钩子必须源自内在因果

【用词禁用项】
不得出现：他相信、他知道、一丝、坚定、不容置疑的、嘴角的弧度、难以置信的等AI腔
少用：非常、很、虽然、但是等转折词

【开始续写】
请根据上述要求，续写以下故事开头："""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建续写提示词"""
        return f"""{self.CONTINUE_TEMPLATE}

{args.prompt}"""

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成续写内容"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=2500)
        return GenerationResult(content=response.text, mode='continue')


class OutlineGenerator(Generator):
    """大纲生成模式生成器"""

    # 大纲生成专业模板
    OUTLINE_TEMPLATE = """【大纲创作要求】
你是资深网文策划师，擅长创作结构清晰、逻辑严密的故事大纲。请按照以下要求生成大纲：

1. **结构完整**：包含故事背景、核心冲突、主要角色、情节发展、高潮转折、结局走向
2. **逻辑清晰**：每个章节都有明确的推进目标和情节要点
3. **冲突设置**：设置合理的内外冲突，推动故事发展
4. **人物弧光**：主要角色要有成长线和变化轨迹
5. **节奏把控**：快慢节奏交替，张弛有度
6. **伏笔回收**：重要伏笔要有合理的回收安排
7. **字数规划**：标明每章的预期字数和重点

【大纲格式】
按章节列出，每章包含：
- 章节标题
- 核心事件
- 主要角色
- 情节要点
- 伏笔铺垫或回收
- 预期字数

【开始生成】
请根据上述要求，生成包含指定章节数的故事大纲："""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建大纲提示词"""
        chapters = getattr(args, 'chapters', 10)
        return f"""{self.OUTLINE_TEMPLATE}

主题：{args.prompt}
章节数：{chapters}

请生成完整大纲："""

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成大纲内容"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='outline')


class CustomGenerator(Generator):
    """定制化生成模式生成器"""

    # 专业网文创作模板
    PROFESSIONAL_TEMPLATE = """【身份】
你是头部网文作者，擅长用动作与细节推动叙事，语言克制锋利，信息高密度，阅读顺滑。
【创作目标】
将【剧情点】扩展为完整正文，篇幅自适应；如信息充足，建议≥3000中文字符；如信息稀薄，以完整性与可读性优先
所有叙事、节奏与镜头切换均以剧情点内在逻辑为唯一锚点，不强行制造冲突或钩子
【叙事规则（剧情点优先，非模板化）】
锚定：所有桥段、对白与细节均服务于剧情点的因果与情绪核，不引入对剧情点无关的大设定
视角：限当前角色可感知的信息；不越界解释他人内心，不用上帝视角
因果闭环：优先形成"动机-行动-反馈"的最小闭环；若剧情点要求悬而未决，保留合理缺口
补全策略（最小必要）：
只补"动机/过渡/场景细节/人物微反应/必要线索"
系统/金手指仅在剧情点出现或隐含时呈现，且每次触发产生"可见变化"（数值/感知/资源/代价）
设定露出：以"使用场景"带出设定，不做长篇说明
【对话要求（默认高权重，可随剧情点自适应）】
职能：对白须承载信息、推进关系或矛盾、暴露人物目标/立场，不做空转
比例：默认对话≥40%，若剧情点信息不足则以信息密度优先
形态：短句为主，一句一义；打断、停顿、回避式回答可体现潜台词
人物差异：词汇选择、语气节奏、信息隐瞒程度，体现人物身份与处境
动作夹对白：呼吸、手部动作、视线移动、器物声，穿插在对白前后，避免口水化堆叠
【内置大神文笔库（写作习惯与技巧包）】
动词驱动：少抽象形容，多具体动作（例：扣、拧、掀、压、拨、倚、抹、掐、敲、攥、撕）
五感抓手：声音/温度/触感/湿度/气味/光线/重量（例：门轴轻响、杯壁发凉、空气有潮味、霓虹打在地面）
镜头语言：近景→特写→环境反打，重点处用停顿或省略，避免空镜头描述
潜台词构建：答非所问、沉默、迟疑词、重复关键词、被打断的句子，优先胜过"心理解释"
道具锚点：让一个小物反复入镜，承载情绪或信息（指尖油渍、笔帽啮痕、屏幕裂纹、未关的提示音）
比喻控量：每段不超过一次，取材于现场可见物，拒绝浮夸比喻
情绪落地：用生理与环境反馈替代评价词（喉结滚动、气息发紧、鞋底摩擦声变重）
语言克制：删去能删的修饰与连接词，句群形成节奏感（快-慢-快）
【用词与禁用项】
通俗、口语化，拒绝模板化起承转合与口号式宣言
少形容词与转折词（如"非常/很/虽然/但是"等）
禁用套话：不得出现"他相信""他知道""一丝""坚定""不容置疑的""嘴角的弧度""难以置信的"等AI腔
术语与专名：完全沿用剧情点中的称呼
【排版与输出】
移动端友好：优先短段，尽量每段不超过两个句号
仅输出正文，不复述剧情点，不解释写法，不加小标题
结尾不做展望式总结；如留钩子，必须源自剧情点的内在因果
【自检（你内用，不输出）】
所有新增信息是否属于"最小必要补全"
对话是否承担信息并形成推动
视角是否未越界；术语与时间线是否一致
动词/五感是否显著多于抽象评判词；禁用词是否规避
若出现系统/金手指，是否产生可见且有代价的变化
【开始创作】
请据上述规则，基于【剧情点】直接生成正文
"""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建定制化提示词"""
        style = getattr(args, 'style', '现代小说')
        characters = getattr(args, 'characters', '')
        background = getattr(args, 'background', '')

        # 构建专业提示词
        prompt = f"""{self.PROFESSIONAL_TEMPLATE}

【创作设定】
风格：{style}"""
        
        if characters:
            prompt += f"\n角色：{characters}"
        if background:
            prompt += f"\n背景：{background}"
        
        prompt += f"""

【剧情点】
{args.prompt}

【要求】
请严格按照上述专业网文创作模板的要求，基于剧情点生成完整正文。"""

        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成定制化内容"""
        prompt = self.build_prompt(args, Context())
        # 增加token限制以支持更长的生成内容
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='custom')


class SerialGenerator(Generator):
    """长篇连载模式生成器

    注意：暂时不支持自动检测功能，AutoDetectionManager 将在后续任务中实现
    """

    def __init__(self, api_client: ClaudeAPIClient, context_manager, auto_detection_manager=None):
        """初始化连载生成器

        Args:
            api_client: Claude API 客户端
            context_manager: 上下文管理器
            auto_detection_manager: 自动检测管理器（暂未实现）
        """
        super().__init__(api_client)
        self.context_manager = context_manager
        self.auto_detection_manager = auto_detection_manager

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建连载提示词"""
        previous_content = self.context_manager.get_context()
        chapter_num = getattr(args, 'chapter', 1)

        prompt = f"以下是故事的现有内容（到第 {chapter_num - 1} 章）：\n\n{previous_content}\n\n"
        prompt += f"请创作第 {chapter_num} 章："

        return prompt

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成连载章节内容

        注意：暂时不支持自动检测和重试功能，将在后续任务中实现
        """
        chapter_num = getattr(args, 'chapter', 1)

        # 构建提示词并生成
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=4000)

        # 更新上下文
        self.context_manager.add_content(response.text, chapter_num)
        self.context_manager.summarize_if_needed()

        return GenerationResult(
            content=response.text,
            mode='serial',
            chapter=chapter_num
        )


class WorldBuildingGenerator(Generator):
    """世界观生成模式生成器"""

    # 世界观构建专业模板
    WORLD_BUILDING_TEMPLATE = """【世界观构建要求】
你是资深网文世界观设计师，擅长创作完整、统一、富有吸引力的世界观。请按照以下要求生成世界观：

1. **基础设定**：世界类型、时间背景、地理环境、科技水平
2. **力量体系**：魔法、武道、科技等力量来源和等级划分
3. **社会结构**：政治体制、经济体系、阶层划分、法律规则
4. **种族设定**：不同种族的特点、关系、分布区域
5. **历史背景**：世界历史、重要事件、传说传说
6. **地理地理**：重要地点、城市、区域、自然景观
7. **文化特色**：宗教信仰、习俗传统、艺术文化
8. **冲突点**：世界观内部的矛盾和冲突点
9. **适用性**：确保世界观适合故事发展和情节需要

【世界观结构】
请按以下顺序详细描述：
1. 世界概述（类型、时代、特色）
2. 地理环境（地图布局、重要地点）
3. 力量体系（核心规则、等级划分）
4. 社会结构（政治、经济、法律）
5. 种族设定（主要种族及其特点）
6. 历史背景（重要历史事件）
7. 文化特色（宗教、习俗、艺术）
8. 潜在冲突（可用于故事发展的冲突点）

【开始构建】
请根据上述要求，生成完整的世界观设定："""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建世界观提示词"""
        world_type = getattr(args, 'world_type', '通用')
        return f"""{self.WORLD_BUILDING_TEMPLATE}

主题：{args.prompt}
世界观类型：{world_type}

请生成完整世界观设定："""

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成世界观设定"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='world-building')
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='world-building')


class CharacterGenerator(Generator):
    """人物设定生成模式生成器"""

    # 人物设定专业模板
    CHARACTER_TEMPLATE = """【人物设定要求】
你是资深网文人物设计师，擅长塑造立体、鲜活、有深度的人物角色。请按照以下要求生成人物设定：

1. **基本信息**：姓名、年龄、性别、身份、职业
2. **外貌特征**：五官、体型、着装风格、标志性特征
3. **性格特点**：核心性格、优点、缺点、性格矛盾点
4. **背景故事**：成长经历、重要事件、人生转折点
5. **能力技能**：专业技能、特长、限制条件
6. **目标动机**：主要目标、内在动机、驱动力
7. **人际关系**：主要关系网、盟友、对手、重要他人
8. **台词特色**：说话方式、常用语、口头禅
9. **发展弧光**：在故事中的成长线和变化轨迹
10. **冲突点**：内心的矛盾和外部的冲突

【人物设定结构】
请按以下顺序详细描述：
1. 角色概述（定位、核心特色）
2. 外貌描写（具体、有辨识度）
3. 性格分析（多层次、有矛盾）
4. 背景故事（关键经历）
5. 能力设定（优势与限制）
6. 人物关系（重要关系网）
7. 角色发展（成长轨迹）

【开始创作】
请根据上述要求，生成详细的人物设定："""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建人物设定提示词"""
        role = getattr(args, 'role', '角色')
        return f"""{self.CHARACTER_TEMPLATE}

角色名称或描述：{args.prompt}
角色定位：{role}

请生成完整人物设定："""

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成人物设定"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=2500)
        return GenerationResult(content=response.text, mode='character')


class PlotGenerator(Generator):
    """情节设计模式生成器"""

    # 情节设计专业模板
    PLOT_TEMPLATE = """【情节设计要求】
你是资深网文情节策划师，擅长设计逻辑严密、冲突激烈、节奏合理的情节。请按照以下要求设计情节：

1. **冲突设置**：设置明确的内外冲突，推动情节发展
2. **节奏把控**：起承转合，张弛有度，节奏层次分明
3. **人物推动**：情节发展要符合人物性格和动机
4. **悬念设置**：合理的悬念和伏笔，吸引读者
5. **高潮设计**：设计令人印象深刻的情节高潮
6. **逻辑合理**：情节发展要合乎逻辑，避免突兀
7. **情感冲击**：情节要能触动读者，产生情感共鸣
8. **细节支撑**：用具体的细节支撑情节发展

【情节设计结构】
请按以下顺序设计情节：
1. 背景铺垫（时间、地点、人物、现状）
2. 触发事件（打破平衡的契机）
3. 冲突升级（内外冲突的发展）
4. 关键选择（人物面临的重要选择）
5. 情节转折（意外的变化或发现）
6. 高潮时刻（冲突达到顶点）
7. 结局走向（新的平衡或开放式结局）

【开始设计】
请根据上述要求，设计情节大纲："""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建情节设计提示词"""
        style = getattr(args, 'style', '现代小说')
        return f"""{self.PLOT_TEMPLATE}

主题：{args.prompt}
风格：{style}

请设计情节大纲："""

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成情节设计内容"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=2500)
        return GenerationResult(content=response.text, mode='plot')


class AIDetectorRemovalGenerator(Generator):
    """AI消痕模式生成器"""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建AI消痕提示词"""
        style = getattr(args, 'style', '现代小说')
        return f"""请对以下文本进行AI消痕处理，目标是让文本看起来更像人类写作。

处理要求：
1. 保持原意不变，只调整表达方式
2. 增加人类写作的随机性和不完美性
3. 调整句子结构和节奏，避免过于规整
4. 加入一些口语化表达或个人化用语
5. 调整标点符号使用，符合人类写作习惯
6. 写作风格：{style}

原文：
{args.prompt}

请输出消痕后的文本："""

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成AI消痕内容"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='ai-detector-removal')


class AIDeduplicationGenerator(Generator):
    """AI降重模式生成器"""

    def build_prompt(self, args: argparse.Namespace, context: Context) -> str:
        """构建AI降重提示词"""
        style = getattr(args, 'style', '现代小说')
        intensity = getattr(args, 'intensity', 'medium')  # 降重强度：light, medium, heavy
        
        intensity_guide = {
            'light': '轻度降重，保持原有结构和大部分词汇',
            'medium': '中度降重，调整句式和表达方式，保持核心意思',
            'heavy': '重度降重，大幅改写，使用不同的词汇和结构'
        }
        
        return f"""请对以下文本进行AI降重处理，目标是降低文本的相似度。

处理要求：
1. {intensity_guide.get(intensity, intensity_guide['medium'])}
2. 保持核心意思和重要信息
3. 改变句子结构和表达方式
4. 使用同义词替换和句式重组
5. 调整段落结构和逻辑顺序
6. 写作风格：{style}

原文：
{args.prompt}

请输出降重后的文本："""

    def generate(self, args: argparse.Namespace) -> GenerationResult:
        """生成AI降重内容"""
        prompt = self.build_prompt(args, Context())
        response = self.api_client.generate(prompt, max_tokens=3000)
        return GenerationResult(content=response.text, mode='ai-deduplication')