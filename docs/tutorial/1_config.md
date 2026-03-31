# 配置系统详解

本文档深入介绍 Youtu-Agent 的配置系统，帮助您理解如何使用 YAML 文件配置 Agent。

## 目录

- [配置系统概览](#配置系统概览)
- [YAML 配置语法](#yaml-配置语法)
- [配置加载流程](#配置加载流程)
- [核心配置类](#核心配置类)
- [实践示例](#实践示例)
- [高级用法](#高级用法)

## 配置系统概览

Youtu-Agent 使用 **Hydra** 和 **Pydantic** 构建了一个强大的配置管理系统：

```python
# 配置加载流程
YAML文件 → Hydra解析 → Python字典 → Pydantic模型 → Agent实例
```

### 目录结构

所有配置文件位于 `configs/` 目录下：

```
configs/
├── model/          # 模型配置（LLM 提供商、模型名称等）
│   └── base.yaml
├── tools/          # 工具包配置（search, python_executor, tabular等）
│   ├── search.yaml
│   ├── python_executor.yaml
│   └── tabular.yaml
├── agents/         # Agent 配置（组合模型+工具+指令）
│   └── simple/
│       ├── base.yaml
│       ├── base_search.yaml
│       └── data_analysis_agent.yaml
└── eval/           # 评估配置
```

## YAML 配置语法

### 基本语法

每个配置文件使用 Hydra 的语法来引用和组合其他配置：

```yaml
# @package _global_     # Hydra 全局包声明
defaults:
  - /model/base@model           # 加载模型配置到 model 字段
  - /tools/search@toolkits.search  # 加载工具到 toolkits.search
  - _self_                      # 包含当前文件的配置

agent:
  name: my-agent
  instructions: "You are a helpful assistant."
```

### 关键概念

#### `defaults` 列表

`defaults` 定义了要加载和合并的配置文件：

- **路径前缀**：`/model/base` 表示 `configs/model/base.yaml`
- **重命名符号**：`@model` 表示将配置加载到 `model` 字段而不是根级别
- **`_self_`**：表示当前文件的配置

#### 配置继承示例

```yaml
# configs/agents/simple/base.yaml
defaults:
  - /model/base@model
  - _self_

agent:
  name: utu-base
  instructions: "You are a helpful assistant."
```

```yaml
# configs/agents/simple/base_search.yaml
defaults:
  - /model/base@model
  - /tools/search@toolkits.search  # 新增搜索工具
  - _self_

agent:
  name: utu-base-search
  instructions: "You are a helpful assistant with search capabilities."
```

### 加载顺序

配置按顺序加载和合并：

1. 首先加载 `defaults` 列表中的配置
2. 然后加载当前文件（`_self_`）
3. 后加载的配置会覆盖先加载的配置

## 配置加载流程

### ConfigLoader 类

```python
from utu.config import ConfigLoader

# 加载 Agent 配置
config = ConfigLoader.load_agent_config("simple/base")

# 加载模型配置
model_config = ConfigLoader.load_model_config("base")

# 加载工具配置
toolkit_config = ConfigLoader.load_toolkit_config("search")
```

### 内部实现

```python
class ConfigLoader:
    config_path = "../../configs"
    version_base = "1.3"

    @classmethod
    def _load_config_to_dict(cls, name: str = "default", config_path: str = None) -> dict:
        config_path = config_path or cls.config_path
        with initialize(config_path=config_path, version_base=cls.version_base):
            cfg = compose(config_name=name)
            OmegaConf.resolve(cfg)
        return OmegaConf.to_container(cfg, resolve=True)

    @classmethod
    def load_agent_config(cls, name: str = "default") -> AgentConfig:
        """加载 Agent 配置"""
        if not name.startswith("agents/"):
            name = "agents/" + name
        cfg = cls._load_config_to_dict(name, config_path="../../configs")
        return AgentConfig(**cfg)
```

## 核心配置类

### ModelConfigs

定义模型配置：

```python
class ModelConfigs(ConfigBaseModel):
    """Overall model config"""
    model_provider: ModelProviderConfig  # LLM 提供商（类型、模型名称、API key等）
    model_settings: ModelSettingsConfig  # 模型设置（temperature, top_p等）
    model_params: ModelParamsConfig      # 模型参数
```

**示例配置**：

```yaml
model_provider:
  type: ${oc.env:UTU_LLM_TYPE}      # 从环境变量读取
  model: ${oc.env:UTU_LLM_MODEL}
  base_url: ${oc.env:UTU_LLM_BASE_URL}
  api_key: ${oc.env:UTU_LLM_API_KEY}
```

### ToolkitConfig

定义工具包配置：

```python
class ToolkitConfig(ConfigBaseModel):
    mode: Literal["builtin", "customized", "mcp"] = "builtin"
    name: str | None = None
    activated_tools: list[str] | None = None  # 激活的工具列表
    config: dict | None = None  # 工具特定配置
    config_llm: ModelConfigs | None = None  # 工具使用的 LLM 配置
```

**示例配置**：

```yaml
# configs/tools/search.yaml
name: search
mode: builtin
activated_tools: null  # null 表示激活所有工具

config:
  search_engine: google  # google | jina | baidu | duckduckgo
  search_params: {"gl": "cn", "hl": "zh-cn"}
  crawl_engine: jina
  crawl_params: {}

config_llm:
  model_provider:
    type: ${oc.env:UTU_LLM_TYPE}
    model: ${oc.env:UTU_LLM_MODEL}
```

### AgentConfig

定义完整的 Agent 配置：

```python
class AgentConfig(ConfigBaseModel):
    type: Literal["simple", "orchestra", "orchestrator", "workforce"] = "simple"
    
    # Simple Agent 配置
    model: ModelConfigs              # 模型配置
    agent: ProfileConfig             # Agent 个人信息（名称、指令等）
    context_manager: ContextManagerConfig  # 上下文管理器
    env: EnvConfig                   # 环境配置
    toolkits: dict[str, ToolkitConfig]  # 工具包字典
    max_turns: int = 50              # 最大对话轮数
```

## 实践示例

### 示例 1：基础 Agent

```yaml
# configs/agents/simple/base.yaml
# @package _global_
defaults:
  - /model/base@model
  - _self_

agent:
  name: utu-base
  instructions: "You are a helpful assistant."
```

```python
from utu.agents import SimpleAgent

agent = SimpleAgent(config="simple/base")
```

### 示例 2：带搜索功能的 Agent

```yaml
# configs/agents/simple/base_search.yaml
# @package _global_
defaults:
  - /model/base@model
  - /tools/search@toolkits.search
  - _self_

agent:
  name: utu-base-search
  instructions: "You are a helpful assistant with search capabilities."
```

### 示例 3：数据分析 Agent

```yaml
# configs/agents/simple/data_analysis_agent.yaml
# @package _global_
defaults:
  - /model/base@model
  - /tools/tabular@toolkits.tabular           # 表格分析工具
  - /tools/python_executor@toolkits.python_executor  # Python 执行器
  - _self_

agent:
  name: data_analysis_agent
  instructions: |-
    You are a helpful assistant that performs data analysis.
    You can analyze tabular data and execute Python code.
```

### 配置解析后的结构

当加载 `data_analysis_agent.yaml` 时，Hydra 会将其解析为：

```python
{
    "model": {
        "model_provider": {...},      # 来自 /model/base
        "model_settings": {...},
        "model_params": {...}
    },
    "toolkits": {
        "tabular": {...},             # 来自 /tools/tabular
        "python_executor": {...}      # 来自 /tools/python_executor
    },
    "agent": {
        "name": "data_analysis_agent",
        "instructions": "..."
    }
}
```

## 高级用法

### 1. 环境变量替换

使用 `${oc.env:VAR_NAME}` 从环境变量读取配置：

```yaml
model_provider:
  type: ${oc.env:UTU_LLM_TYPE}
  model: ${oc.env:UTU_LLM_MODEL}
  base_url: ${oc.env:UTU_LLM_BASE_URL}
  api_key: ${oc.env:UTU_LLM_API_KEY}
```

### 2. 多行指令

使用 YAML 的多行字符串语法：

```yaml
agent:
  instructions: |-
    You are a helpful assistant.
    
    Keep in mind that:
    - Always be polite
    - Provide accurate information
    - Show your reasoning process
```

### 3. 条件加载

可以通过编程方式选择不同的配置：

```python
config_name = "simple/base_search" if use_search else "simple/base"
agent = SimpleAgent(config=config_name)
```

### 4. 自定义工具配置

为工具指定特定的 LLM 或参数：

```yaml
toolkits:
  search:
    mode: builtin
    config:
      search_engine: google
      crawl_engine: jina
    config_llm:  # 工具可以有自己的 LLM
      model_provider:
        type: chat.completions
        model: gpt-4
```

## 常见问题

### Q: 如何创建一个新的 Agent 配置？

A: 在 `configs/agents/` 下创建新的 YAML 文件，继承基础配置并添加所需的工具：

```yaml
defaults:
  - /model/base@model
  - /tools/search@toolkits.search
  - _self_

agent:
  name: my-custom-agent
  instructions: "Your custom instructions here."
```

### Q: 如何覆盖父配置的字段？

A: 直接在配置文件中重新定义该字段，后加载的配置会覆盖先加载的：

```yaml
defaults:
  - /model/base@model  # model.temperature = 0.7
  - _self_

model:
  model_settings:
    temperature: 0.9  # 覆盖为 0.9
```

### Q: 如何处理配置错误？

A: Pydantic 会自动验证配置。常见错误：

- **缺少必需字段**：检查 YAML 文件是否包含所有必需字段
- **类型错误**：确保字段类型正确（如 `max_turns` 应为整数）
- **路径错误**：检查 `defaults` 中的路径是否正确

## 总结

Youtu-Agent 的配置系统具有以下优势：

✅ **模块化**：通过组合基础配置快速创建新 Agent  
✅ **类型安全**：使用 Pydantic 进行自动验证  
✅ **灵活性强**：支持环境变量、条件加载等高级特性  
✅ **易于维护**：配置与代码分离，便于管理  

通过理解本文档的内容，您应该能够：

1. 理解 YAML 配置文件的语法和结构
2. 创建和修改 Agent 配置
3. 理解配置加载和解析的过程
4. 使用高级功能定制 Agent 行为

下一步，您可以查看 [Agent 详解](./agents.md) 了解更多关于不同类型 Agent 的信息。
