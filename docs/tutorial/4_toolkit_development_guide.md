# 工具包开发指南

本文档介绍如何在 Youtu-Agent 中开发自定义工具包。

## 目录

- [工具包架构概览](#工具包架构概览)
- [快速开始](#快速开始)
- [详细步骤](#详细步骤)
- [进阶主题](#进阶主题)
- [最佳实践](#最佳实践)
- [调试与测试](#调试与测试)

## 工具包架构概览

### 核心概念

**工具包（Toolkit）**是一组相关工具的集合，提供特定的功能领域。例如：
- `SearchToolkit`: 提供网络搜索功能
- `PythonExecutorToolkit`: 提供 Python 代码执行功能
- `DocumentToolkit`: 提供文档处理功能

### 架构层次

```
ToolkitConfig (配置)
    ↓
AsyncBaseToolkit (基类)
    ↓
@register_tool (工具装饰器)
    ↓
FunctionTool (openai-agents)
```

### 目录结构

```
utu/tools/
├── base.py              # 基类和工具装饰器
├── utils.py             # 工具函数
├── __init__.py          # 工具包注册
├── search_toolkit.py    # 搜索工具包示例
├── python_executor_toolkit.py  # Python 执行器示例
└── ... (其他工具包)
```

## 快速开始

### 步骤 1: 创建工具包类

创建一个继承自 `AsyncBaseToolkit` 的类：

```python
from utu.tools.base import AsyncBaseToolkit, register_tool
from utu.config import ToolkitConfig

class MyToolkit(AsyncBaseToolkit):
    """我的自定义工具包"""
    
    def __init__(self, config: ToolkitConfig = None):
        super().__init__(config)
        # 初始化代码
    
    @register_tool
    async def my_tool(self, param1: str, param2: int) -> str:
        """工具描述
        
        Args:
            param1: 参数1的说明
            param2: 参数2的说明
        
        Returns:
            返回值的说明
        """
        # 工具实现
        return "结果"
```

### 步骤 2: 注册工具包

在 `utu/tools/__init__.py` 中注册：

```python
from .my_toolkit import MyToolkit

TOOLKIT_MAP: dict[str, type[AsyncBaseToolkit]] = {
    # ... 其他工具包
    "my_toolkit": MyToolkit,  # 添加这一行
}
```

### 步骤 3: 创建配置文件

在 `configs/tools/` 目录下创建配置文件：

```yaml
name: my_toolkit
mode: builtin
activated_tools: null  # null 表示激活所有工具
# config:
#   自定义配置项
```

### 步骤 4: 在 Agent 中使用

在 Agent 配置文件中引用：

```yaml
# configs/agents/simple/my_agent.yaml
# @package _global_
defaults:
  - /model/base@model
  - /tools/my_toolkit@toolkits.my_toolkit
  - _self_

agent:
  name: my_agent
  instructions: "使用我的工具包完成任务"
```

## 详细步骤

### 1. 理解 AsyncBaseToolkit

`AsyncBaseToolkit` 是工具包的基类，提供以下功能：

```python
class AsyncBaseToolkit:
    def __init__(self, config: ToolkitConfig | dict | None = None)
    @property
    def tools_map(self) -> dict[str, Callable]  # 获取所有工具
    def get_tools_map_func(self) -> dict[str, Callable]  # 过滤后的工具
    def get_tools_in_agents(self) -> list[FunctionTool]  # Agent 格式
    def get_tools_in_openai(self) -> list[dict]  # OpenAI 格式
    def get_tools_in_mcp(self) -> list[types.Tool]  # MCP 格式
    async def call_tool(self, name: str, arguments: dict) -> str  # 调用工具
```

### 2. 使用 @register_tool 装饰器

`@register_tool` 装饰器用于将方法注册为工具：

```python
from utu.tools.base import register_tool

class MyToolkit(AsyncBaseToolkit):
    @register_tool  # 使用函数名作为工具名
    async def my_tool(self):
        pass
    
    @register_tool("custom_name")  # 使用自定义名称
    async def another_tool(self):
        pass
```

**重要提示**：
- 装饰器会自动从函数文档字符串提取描述
- 参数类型注解用于生成 JSON Schema
- 使用详细的 docstring 提高工具使用准确性

### 3. 编写工具函数

#### 基本结构

```python
@register_tool
async def my_tool(self, param1: str, param2: int = 5) -> dict:
    """工具描述
    
    详细说明工具的功能和使用场景。
    
    Args:
        param1: 参数1的描述
        param2: 参数2的描述（可选，默认值5）
    
    Returns:
        返回值的描述
    """
    # 实现逻辑
    result = await some_async_operation(param1, param2)
    return result
```

#### 编写高质量文档

好的文档应该包含：
1. **简要描述**：一句话说明工具功能
2. **详细说明**：使用场景、注意事项
3. **参数说明**：每个参数的类型、含义、约束
4. **返回值说明**：返回值的结构和含义
5. **使用示例**：如果有的话

```python
@register_tool
async def search(self, query: str, num_results: int = 5) -> dict:
    """网络搜索工具
    
    通过网络搜索引擎获取信息。
    
    Tips:
        1. 查询词应该具体，避免过于模糊或过长
        2. 可以添加 Google 搜索操作符：
           - " " 精确匹配
           - -xxx 排除
           - filetype:xxx 文件类型
           - site:xxx 特定网站
    
    Args:
        query: 搜索查询词
        num_results: 返回结果数量（1-10，默认5）
    
    Returns:
        {
            "results": [
                {"title": "...", "link": "...", "snippet": "..."}
            ]
        }
    """
    # 实现
```

### 4. 访问配置

工具包可以通过 `self.config` 访问配置：

```python
class MyToolkit(AsyncBaseToolkit):
    def __init__(self, config: ToolkitConfig = None):
        super().__init__(config)
        # 访问配置
        api_key = self.config.config.get("api_key")
        timeout = self.config.config.get("timeout", 30)
        
        # 访问 LLM 配置（如果有）
        if self.config.config_llm:
            llm_model = self.config.config_llm.model_provider.model
```

### 5. 实现异步操作

工具包支持异步操作，使用 `async/await`：

```python
@register_tool
async def fetch_data(self, url: str) -> dict:
    """从 URL 获取数据"""
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            data = await response.json()
    return data
```

### 6. 工具过滤

通过 `activated_tools` 配置可以控制哪些工具可用：

```yaml
# configs/tools/my_toolkit.yaml
name: my_toolkit
mode: builtin
activated_tools: ["tool1", "tool2"]  # 只激活这两个工具
```

如果设置为 `null`，则激活所有工具。

## 进阶主题

### 1. 依赖外部服务

如果你的工具包依赖外部 API：

```python
from utu.utils import get_logger

logger = get_logger(__name__)

class MyToolkit(AsyncBaseToolkit):
    def __init__(self, config: ToolkitConfig = None):
        super().__init__(config)
        
        # 从环境变量或配置获取 API key
        api_key = self.config.config.get("api_key") or os.getenv("MY_API_KEY")
        if not api_key:
            raise ValueError("API key not configured")
        
        self.client = MyAPIClient(api_key)
    
    @register_tool
    async def call_api(self, endpoint: str) -> dict:
        logger.info(f"Calling API endpoint: {endpoint}")
        result = await self.client.fetch(endpoint)
        return result
```

### 2. 使用 LLM

工具包可以使用 LLM（通过 `config_llm` 配置）：

```python
from utu.utils import SimplifiedAsyncOpenAI

class MyToolkit(AsyncBaseToolkit):
    def __init__(self, config: ToolkitConfig = None):
        super().__init__(config)
        
        # 初始化 LLM
        if self.config.config_llm:
            self.llm = SimplifiedAsyncOpenAI(
                **self.config.config_llm.model_provider.model_dump()
            )
    
    @register_tool
    async def analyze(self, text: str) -> str:
        """使用 LLM 分析文本"""
        prompt = f"Analyze this text: {text}"
        result = await self.llm.query_one(
            messages=[{"role": "user", "content": prompt}]
        )
        return result
```

配置文件：

```yaml
config_llm:
  model_provider:
    type: ${oc.env:UTU_LLM_TYPE}
    model: ${oc.env:UTU_LLM_MODEL}
```

### 3. 复杂的返回类型

工具可以返回复杂的数据结构：

```python
from typing import List
from pydantic import BaseModel

class SearchResult(BaseModel):
    title: str
    url: str
    summary: str

@register_tool
async def search(self, query: str) -> List[SearchResult]:
    """搜索并返回结构化结果"""
    results = await self._perform_search(query)
    return [SearchResult(**r) for r in results]
```

### 4. 错误处理

在工具中添加错误处理：

```python
@register_tool
async def risky_operation(self, input_data: str) -> dict:
    """可能有风险的操作"""
    try:
        result = await self._do_something(input_data)
        return {"status": "success", "data": result}
    except Exception as e:
        logger.error(f"Operation failed: {e}")
        return {"status": "error", "message": str(e)}
```

## 最佳实践

### 1. 命名规范

- **工具包类名**：使用 `PascalCase`，如 `SearchToolkit`
- **工具方法名**：使用 `snake_case`，如 `search_web`
- **配置文件**：使用 `snake_case`，如 `search.yaml`

### 2. 文档规范

遵循 Google 风格的 docstring：

```python
@register_tool
async def my_tool(self, param1: str, param2: int = 5) -> dict:
    """简短描述（一句话）
    
    详细描述工具的功能和使用场景。
    可以有多行。
    
    Tips:
        1. 提供使用技巧
        2. 常见注意事项
    
    Args:
        param1: 参数1的详细说明
        param2: 参数2的详细说明，包括可选值和默认值
    
    Returns:
        返回值的详细描述，包括数据结构
    
    Raises:
        ValueError: 当参数无效时
        RuntimeError: 当操作失败时
    """
```

### 3. 日志记录

使用日志记录工具调用：

```python
from utu.utils import get_logger, oneline_object

logger = get_logger(__name__)

@register_tool
async def my_tool(self, param: str) -> dict:
    logger.info(f"[tool] my_tool: {oneline_object({'param': param})}")
    
    result = await self._do_work(param)
    
    logger.info(f"Result: {oneline_object(result)}")
    return result
```

### 4. 配置验证

在 `__init__` 中验证配置：

```python
def __init__(self, config: ToolkitConfig = None):
    super().__init__(config)
    
    # 验证必需配置
    required_configs = ["api_key", "base_url"]
    for key in required_configs:
        if key not in self.config.config:
            raise ValueError(f"Missing required config: {key}")
```

### 5. 工具职责单一

每个工具应该只做一件事：

```python
# ❌ 不好
@register_tool
async def search_and_analyze_and_save(self, query: str):
    # 太多职责
    pass

# ✅ 好
@register_tool
async def search(self, query: str) -> dict:
    pass

@register_tool
async def analyze(self, data: dict) -> str:
    pass

@register_tool
async def save(self, data: dict, path: str) -> str:
    pass
```

## 调试与测试

### 1. 测试工具包

创建简单的测试脚本：

```python
import asyncio
from utu.config import ConfigLoader
from utu.tools import TOOLKIT_MAP

async def test_my_toolkit():
    # 加载配置
    config = ConfigLoader.load_toolkit_config("my_toolkit")
    
    # 创建工具包实例
    toolkit = TOOLKIT_MAP["my_toolkit"](config=config)
    
    # 检查工具
    print("Available tools:", list(toolkit.tools_map.keys()))
    
    # 测试工具
    result = await toolkit.call_tool("my_tool", {"param1": "test"})
    print("Result:", result)

asyncio.run(test_my_toolkit())
```

### 2. 使用 Agent 测试

创建测试 Agent：

```yaml
# configs/agents/test/my_toolkit_test.yaml
# @package _global_
defaults:
  - /model/base@model
  - /tools/my_toolkit@toolkits.my_toolkit
  - _self_

agent:
  name: test_agent
  instructions: "测试我的工具包"
```

运行测试：

```bash
uv run python scripts/cli_chat.py --config test/my_toolkit_test
```

### 3. 常见问题

**问题 1**: 工具没有显示在 Agent 中

**检查**:
1. 是否注册到 `TOOLKIT_MAP`？
2. 配置文件路径是否正确？
3. Agent 配置中是否正确引用？

**问题 2**: 工具调用失败

**检查**:
1. 日志中是否有错误信息？
2. 配置是否正确（API keys 等）？
3. 参数类型是否匹配？

**问题 3**: 工具描述不完整

**检查**:
1. docstring 是否完整？
2. 参数是否有类型注解？
3. 是否有使用示例？

## 示例：完整的工具包

参考现有的工具包作为示例：

- **简单工具包**: `utu/tools/user_interaction_toolkit.py`
- **中等复杂度**: `utu/tools/search_toolkit.py`
- **复杂工具包**: `utu/tools/python_executor_toolkit.py`

## 总结

开发工具包的步骤：

1. ✅ 创建继承 `AsyncBaseToolkit` 的类
2. ✅ 使用 `@register_tool` 装饰器注册工具
3. ✅ 编写详细的文档字符串
4. ✅ 在 `__init__.py` 中注册工具包
5. ✅ 创建配置文件
6. ✅ 测试工具包

**记住**：
- 保持工具职责单一
- 编写清晰的文档
- 添加错误处理和日志
- 遵循命名规范

祝您开发顺利！🚀
