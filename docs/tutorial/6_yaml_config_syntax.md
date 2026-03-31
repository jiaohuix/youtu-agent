# YAML 配置语法和用法详解

本文档详细介绍 youtu-agent 项目中 YAML 配置文件的语法和用法，包括 Hydra 和 OmegaConf 的核心概念。

## 目录

- [1. YAML 基础语法](#1-yaml-基础语法)
- [2. Hydra 配置系统](#2-hydra-配置系统)
- [3. OmegaConf 变量解析](#3-omegaconf-变量解析)
- [4. 配置继承和组合](#4-配置继承和组合)
- [5. 实际示例](#5-实际示例)
- [6. 最佳实践](#6-最佳实践)

## 1. YAML 基础语法

### 1.1 基本结构

```yaml
# 注释以 # 开头
key: value                    # 键值对
nested:
  sub_key: sub_value         # 嵌套结构
list:
  - item1                    # 列表项
  - item2
  - item3
```

### 1.2 数据类型

```yaml
# 字符串
name: "hello world"
description: |
  多行字符串
  可以跨行显示

# 数字
count: 42
temperature: 0.3

# 布尔值
enabled: true
disabled: false

# 列表
tools: ["search", "python_executor", "tabular"]

# 字典
model_settings:
  temperature: 0.3
  top_p: 0.95
```

## 2. Hydra 配置系统

Hydra 是 Facebook 开发的配置管理框架，提供了强大的配置组合和覆盖功能。

### 2.1 包声明 (@package)

```yaml
# @package _global_
defaults:
  - /model/base@model
  - /tools/search@toolkits.search
  - _self_

agent:
  name: my_agent
```

**作用**：
- `@package _global_`：将配置内容放在全局命名空间
- 避免配置嵌套，直接访问顶级字段

### 2.2 默认配置 (defaults)

```yaml
defaults:
  - /model/base@model                    # 加载基础模型配置
  - /tools/search@toolkits.search        # 加载搜索工具配置
  - /tools/python_executor@toolkits.python_executor
  - _self_                               # 当前配置文件的内容
```

**语法说明**：
- `/path/to/config`：配置文件路径
- `@new_name`：重命名字段
- `_self_`：当前配置文件

### 2.3 字段重命名 (@)

```yaml
# 原始配置 /model/base.yaml
model_provider:
  type: openai
  model: gpt-4

# 使用 @ 重命名
defaults:
  - /model/base@model  # 将 model_provider 重命名为 model

# 结果：model.model_provider.type = "openai"
```

### 2.4 Hydra 核心函数详解

#### 2.4.1 initialize() 函数

```python
from hydra import initialize

# initialize() 初始化 Hydra 配置系统
with initialize(config_path="configs", version_base="1.3"):
    # 在这个上下文中可以使用 compose() 等函数
    pass
```

**参数说明**：
- `config_path`: 配置文件的搜索路径
- `version_base`: Hydra 版本基础，用于兼容性

**作用**：
- 设置配置搜索路径
- 初始化 Hydra 运行时环境
- 创建配置上下文管理器

#### 2.4.2 compose() 函数

```python
from hydra import compose

with initialize(config_path="configs", version_base="1.3"):
    # compose() 根据配置名称组合配置文件
    cfg = compose(config_name="agents/simple/my_agent")
```

**参数说明**：
- `config_name`: 配置文件的名称（不包含 .yaml 扩展名）

**工作流程**：
1. 读取指定的配置文件
2. 解析 `defaults` 列表
3. 按顺序加载和合并配置
4. 处理 `@` 重命名语法
5. 返回 OmegaConf 对象

#### 2.4.3 配置路径解析

```python
# utu/config/loader.py
class ConfigLoader:
    config_path = "../../configs"  # 相对于 utu/config/loader.py
    
    @classmethod
    def load_agent_config(cls, name: str = "default") -> AgentConfig:
        # 路径解析：
        # utu/config/loader.py 位置：/path/to/youtu-agent/utu/config/
        # ../../configs 解析为：/path/to/youtu-agent/configs
        cfg = cls._load_config_to_dict(name, config_path="../../configs")
```

**路径解析示例**：
```python
import os

# 当前文件位置
current_file = "/home/jhx/Projects/opensourced/youtu-agent/utu/config/loader.py"
print(f"当前文件: {current_file}")

# 相对路径解析
relative_path = "../../configs"
absolute_path = os.path.abspath(os.path.join(os.path.dirname(current_file), relative_path))
print(f"解析路径: {absolute_path}")
# 输出: /home/jhx/Projects/opensourced/youtu-agent/configs
```

## 3. OmegaConf 变量解析

OmegaConf 提供了强大的变量解析功能，支持环境变量和配置引用。

### 3.0 OmegaConf 核心函数详解

#### 3.0.1 resolve() 函数

```python
from omegaconf import OmegaConf

# resolve() 解析配置中的变量引用
cfg = OmegaConf.load("config.yaml")
OmegaConf.resolve(cfg)  # 解析所有变量引用
```

**作用**：
- 解析 `${oc.env:VAR_NAME}` 环境变量引用
- 解析 `${config.key}` 配置引用
- 替换所有占位符为实际值

#### 3.0.2 to_container() 函数

```python
from omegaconf import OmegaConf

# to_container() 将 OmegaConf 对象转换为 Python 字典
cfg = OmegaConf.load("config.yaml")
result = OmegaConf.to_container(cfg, resolve=True)
```

**参数说明**：
- `resolve=True`: 是否在转换前解析变量引用

**作用**：
- 将 OmegaConf 对象转换为普通 Python dict
- 便于 Pydantic 模型解析
- 避免 JSON 序列化错误

### 3.1 环境变量解析

```yaml
# 使用环境变量
model_provider:
  type: ${oc.env:UTU_LLM_TYPE}           # 从环境变量获取
  model: ${oc.env:UTU_LLM_MODEL}
  api_key: ${oc.env:UTU_LLM_API_KEY}
  base_url: ${oc.env:UTU_LLM_BASE_URL}

# 设置环境变量
export UTU_LLM_TYPE=openai
export UTU_LLM_MODEL=gpt-4o-mini
```

### 3.2 配置引用

```yaml
# 引用其他配置值
database:
  host: localhost
  port: 5432
  url: "postgresql://${database.host}:${database.port}/mydb"
```

### 3.3 条件解析

```yaml
# 条件解析
model_settings:
  temperature: ${oc.env:UTU_TEMPERATURE,0.3}  # 默认值 0.3
  max_tokens: ${oc.env:UTU_MAX_TOKENS,1000}   # 默认值 1000
```

## 4. 配置继承和组合

### 4.1 基础配置

```yaml
# configs/model/base.yaml
model_provider:
  type: ${oc.env:UTU_LLM_TYPE}
  model: ${oc.env:UTU_LLM_MODEL}

model_settings:
  temperature: 0.3
  top_p: 0.95
  extra_body:
    enable_thinking: false
```

### 4.2 工具配置

```yaml
# configs/tools/search.yaml
name: search
mode: builtin
activated_tools: null
config:
  search_engine: google
  crawl_engine: playwright
```

### 4.3 Agent 配置组合

```yaml
# configs/agents/simple/my_agent.yaml
# @package _global_
defaults:
  - /model/base@model                    # 继承基础模型配置
  - /tools/search@toolkits.search        # 添加搜索工具
  - /tools/python_executor@toolkits.python_executor
  - _self_

agent:
  name: my_agent
  instructions: "你是一个有用的助手"

# 模型设置覆盖
model:
  model_settings:
    temperature: 0.7  # 覆盖基础配置的 0.3
```

## 5. 实际示例

### 5.1 简单 Agent 配置

```yaml
# configs/agents/simple/data_analysis_agent.yaml
# @package _global_
defaults:
  - /model/base@model
  - /tools/tabular@toolkits.tabular
  - /tools/python_executor@toolkits.python_executor
  - _self_

agent:
  name: data_analysis_agent
  instructions: |-
    你是一个数据分析助手，专门处理表格数据和执行 Python 代码。
    你的任务是：
    1. 分析提供的表格数据
    2. 执行 Python 代码进行数据处理
    3. 生成清晰的分析报告

model:
  model_settings:
    temperature: 0.2  # 降低随机性，提高准确性
```

### 5.2 多 Agent 系统配置

```yaml
# configs/agents/orchestra/base.yaml
# @package _global_
defaults:
  - /model/base@planner_model
  - /model/base@reporter_model
  - /agents/simple/search_agent@workers.SearchAgent
  - _self_

type: orchestra

workers_info:
  - name: SearchAgent
    desc: 信息检索和数据收集专家
    strengths: 网络搜索、信息检索、研究材料收集、API 数据获取
    weaknesses: 无法访问私有数据库，仅检索（无内容创建/修改）
```

### 5.3 MCP 工具包配置

```yaml
# configs/agents/examples/mcp/multiple_sse.yaml
# @package _global_
defaults:
  - /model/base@model
  - _self_

agent:
  name: multiple_sse_example
  instructions: "使用可用工具回答问题。只使用工具包中实际可用的工具。"

toolkits:
  server_1:
    name: server_1
    mode: mcp
    activated_tools: null
    mcp_transport: sse
    config:
      {"url": "http://localhost:8000/sse"}

  server_2:
    name: server_2
    mode: mcp
    activated_tools: null
    mcp_transport: sse
    config:
      {"url": "http://localhost:8001/sse"}

model:
  model_settings:
    extra_body:
      enable_thinking: false
```

## 6. 最佳实践

### 6.1 配置组织

```
configs/
├── model/                    # 模型配置
│   ├── base.yaml
│   ├── gpt4.yaml
│   └── claude.yaml
├── tools/                    # 工具配置
│   ├── search.yaml
│   ├── python_executor.yaml
│   └── my_toolkit.yaml
├── agents/                   # Agent 配置
│   ├── simple/
│   ├── orchestra/
│   ├── orchestrator/
│   └── workforce/
└── eval/                     # 评估配置
    └── base.yaml
```

### 6.2 命名规范

- **配置文件**：使用 `snake_case.yaml`
- **Agent 名称**：使用 `snake_case`
- **工具包名称**：使用 `snake_case`
- **环境变量**：使用 `UTU_` 前缀

### 6.3 配置验证

```python
# 使用 Pydantic 进行配置验证
from utu.config import AgentConfig, ModelConfigs, ToolkitConfig

# 加载并验证配置
config = ConfigLoader.load_agent_config("simple/my_agent")
print(f"Agent: {config.agent.name}")
print(f"Tools: {list(config.toolkits.keys())}")
```

### 6.4 环境变量管理

```bash
# .env 文件示例
UTU_LLM_TYPE=openai
UTU_LLM_MODEL=gpt-4o-mini
UTU_LLM_API_KEY=your_api_key_here
UTU_LLM_BASE_URL=https://api.openai.com/v1
UTU_TEMPERATURE=0.3
UTU_MAX_TOKENS=1000
```

### 6.5 完整配置加载流程

```python
# 完整的配置加载流程示例
from hydra import compose, initialize
from omegaconf import OmegaConf
import os

print('=== ConfigLoader 工作流程详解 ===')

# 1. 路径解析
print('1. 路径解析:')
print('   - utu/config/loader.py 位置: /home/jhx/Projects/opensourced/youtu-agent/utu/config/')
print('   - config_path = "../../configs"')
print('   - 解析为: /home/jhx/Projects/opensourced/youtu-agent/configs')

# 2. Hydra 语法
print('\n2. Hydra 语法:')
print('   - initialize(): 初始化配置系统，设置搜索路径')
print('   - compose(): 根据 defaults 列表组合配置')
print('   - @ 语法: 重命名字段，如 /model/base@model')

# 3. OmegaConf 语法
print('\n3. OmegaConf 语法:')
print('   - resolve(): 解析 ${oc.env:VAR} 环境变量')
print('   - to_container(): 转换为 Python dict')

# 4. 实际加载示例
print('\n4. 实际加载示例:')

# 设置环境变量
os.environ["UTU_LLM_TYPE"] = "openai"
os.environ["UTU_LLM_MODEL"] = "gpt-4o-mini"

config_path = 'configs'
name = 'agents/examples/my_toolkit_agent'

# 步骤1: 初始化 Hydra
with initialize(config_path=config_path, version_base='1.3'):
    print('   ✓ Hydra 初始化完成')
    
    # 步骤2: 组合配置
    cfg = compose(config_name=name)
    print('   ✓ 配置组合完成')
    
    # 步骤3: 解析变量
    OmegaConf.resolve(cfg)
    print('   ✓ 变量解析完成')
    
    # 步骤4: 转换为字典
    result = OmegaConf.to_container(cfg, resolve=True)
    print('   ✓ 转换为字典完成')
    
    print(f'\n最终结果:')
    print(f'   - Agent name: {result.get("agent", {}).get("name", "未找到")}')
    print(f'   - Toolkits: {list(result.get("toolkits", {}).keys())}')
    print(f'   - Model type: {result.get("model", {}).get("model_provider", {}).get("type", "未找到")}')
```

### 6.6 调试配置

```python
# 调试配置加载
from hydra import compose, initialize
from omegaconf import OmegaConf

# 设置环境变量
import os
os.environ["UTU_LLM_TYPE"] = "openai"
os.environ["UTU_LLM_MODEL"] = "gpt-4o-mini"

# 加载配置
with initialize(config_path="configs", version_base="1.3"):
    cfg = compose(config_name="agents/simple/my_agent")
    OmegaConf.resolve(cfg)
    result = OmegaConf.to_container(cfg, resolve=True)
    
    print("配置加载成功:")
    print(f"- Agent: {result.get('agent', {}).get('name')}")
    print(f"- Tools: {list(result.get('toolkits', {}).keys())}")
```

## 7. 核心函数总结

### 7.1 Hydra 核心函数

| 函数 | 作用 | 参数 | 示例 |
|------|------|------|------|
| `initialize()` | 初始化 Hydra 配置系统 | `config_path`, `version_base` | `initialize(config_path="configs", version_base="1.3")` |
| `compose()` | 组合配置文件 | `config_name` | `compose(config_name="agents/simple/my_agent")` |

### 7.2 OmegaConf 核心函数

| 函数 | 作用 | 参数 | 示例 |
|------|------|------|------|
| `resolve()` | 解析变量引用 | `cfg` | `OmegaConf.resolve(cfg)` |
| `to_container()` | 转换为 Python 字典 | `cfg`, `resolve` | `OmegaConf.to_container(cfg, resolve=True)` |

### 7.3 配置加载流程

```python
# 1. 初始化 Hydra
with initialize(config_path="configs", version_base="1.3"):
    # 2. 组合配置
    cfg = compose(config_name="agents/simple/my_agent")
    # 3. 解析变量
    OmegaConf.resolve(cfg)
    # 4. 转换为字典
    result = OmegaConf.to_container(cfg, resolve=True)
```

## 总结

YAML 配置系统是 youtu-agent 的核心，通过 Hydra 和 OmegaConf 提供了：

1. **灵活的配置组合**：通过 `defaults` 和 `@` 语法
2. **环境变量支持**：通过 `${oc.env:VAR}` 语法
3. **配置继承**：通过包声明和路径解析
4. **类型安全**：通过 Pydantic 模型验证
5. **核心函数**：`initialize()`, `compose()`, `resolve()`, `to_container()`

掌握这些语法和概念，可以高效地配置和管理 youtu-agent 的各种组件。
