# Agent 类型详解与配置路径说明

本文档深入解释 Youtu-Agent 中三种多 Agent 系统的区别：**Orchestra**、**Orchestrator** 和 **Workforce**，以及配置文件路径前缀的定义。

## 三种 Agent 类型对比

### 1. Orchestra Agent（乐团模式）

**设计理念**：一次性规划，顺序执行，最终合成报告

**执行流程**：
```
输入 → [规划器] → 制定完整计划 → [工作者们顺序执行] → [报告者] → 最终答案
```

**核心组件**：
- **Planner（规划器）**：一次性生成完整的任务计划
- **Workers（工作者们）**：按顺序执行计划中的每个子任务
- **Reporter（报告者）**：整合所有工作结果，生成最终报告

**特点**：
- ✅ 规划一步到位，适合任务结构清晰的情况
- ✅ 执行顺序固定，便于追踪
- ❌ 无法动态调整计划
- ❌ 所有任务必须按顺序完成

**适用场景**：
- 研究任务（文献检索 → 分析 → 总结）
- 数据分析任务（数据获取 → 处理 → 可视化）
- 内容创作（调研 → 草拟 → 润色）

**代码示例**：
```python
from utu.agents import OrchestraAgent

agent = OrchestraAgent(config="orchestra/base")
result = await agent.run("研究 Python 异步编程的最佳实践")
```

**配置文件示例**：
```yaml
# configs/agents/orchestra/base.yaml
defaults:
  - /model/base@planner_model      # 规划器模型
  - /model/base@reporter_model     # 报告者模型
  - /agents/simple/search_agent@workers.SearchAgent  # 工作者

type: orchestra

workers_info:
  - name: SearchAgent
    desc: information retrieval
    strengths: Web search, information retrieval
    weaknesses: No content creation
```

---

### 2. Orchestrator Agent（编排模式）

**设计理念**：逐步规划，动态调整，支持多轮对话

**执行流程**：
```
输入 → [路由器/编排器] → [选择下一个任务] → [工作者执行] → [更新状态]
                                           ↑__________________|
                                      （循环直到完成）
```

**核心组件**：
- **Router（路由器）**：决策哪个工作者处理当前任务
- **Orchestrator（编排器）**：管理整体流程和状态
- **Workers（工作者们）**：执行具体任务

**特点**：
- ✅ 支持动态决策和调整
- ✅ 支持多轮对话和历史记忆
- ✅ 更灵活的任务分配
- ✅ 可以中断和继续
- ❌ 规划能力较弱（主要靠路由）
- ❌ 依赖良好的工作者选择策略

**适用场景**：
- 客服对话系统
- 交互式任务助手
- 需要上下文记忆的场景
- 多样化任务处理

**代码示例**：
```python
from utu.agents import OrchestratorAgent

agent = OrchestratorAgent(config="orchestrator/base")
recorder = await agent.run("帮我查找天气并写一首诗")
```

**配置文件示例**：
```yaml
# configs/agents/orchestrator/base.yaml
defaults:
  - /model/base@orchestrator_model           # 编排器模型
  - /agents/router/base@orchestrator_router  # 路由器
  - /agents/simple/search_agent@orchestrator_workers.SearchAgent

type: orchestrator

orchestrator_config:
  name: BaseOrchestratorAgent
  examples_path: plan_examples/chain.json
  add_chitchat_subagent: true  # 自动添加闲聊子智能体

orchestrator_workers_info:
  - name: SearchAgent
    description: information retrieval specialist
```

---

### 3. Workforce Agent（工作队伍模式）

**设计理念**：持续规划、分配、执行、检查循环，支持复杂的长期任务

**执行流程**：
```
输入 → [规划器] → [分配器] → [执行器] → [检查] → [更新计划]
                               ↑_______________________|
                          （循环直到所有任务完成）
                         ↓
                     [答案提取器] → 最终答案
```

**核心组件**：
- **Planner（规划器）**：持续生成和更新任务计划
- **Assigner（分配器）**：决定下一个任务分配给哪个执行者
- **Executor（执行器们）**：执行具体的任务
- **Answerer（答案提取器）**：从最终结果中提取答案
- **动态规划**：每次任务执行后可以重新规划

**特点**：
- ✅ 最灵活，支持动态重新规划
- ✅ 可以处理复杂的长期任务
- ✅ 支持任务重试和失败恢复
- ✅ 适合复杂的多步骤问题
- ❌ 最复杂，开销最大
- ❌ 需要精心设计的规划策略

**适用场景**：
- 复杂的研究任务
- 多步骤的程序开发
- 需要反复迭代的任务
- 长期规划和执行

**代码示例**：
```python
from utu.agents import WorkforceAgent

agent = WorkforceAgent(config="workforce/base")
result = await agent.run("设计并实现一个完整的 Web 应用")
```

**配置文件示例**：
```yaml
# configs/agents/workforce/base.yaml
defaults:
  - /model/base@workforce_planner_model      # 规划器
  - /model/base@workforce_assigner_model     # 分配器
  - /model/base@workforce_answerer_model     # 答案提取器
  - /agents/simple/search_agent@workforce_executor_agents.SearchAgent

type: workforce

workforce_executor_config:
  max_tries: 2           # 任务最大重试次数
  return_summary: true   # 返回摘要

workforce_executor_infos:
  - name: SearchAgent
    description: information discovery specialist
```

---

## 三者的核心区别总结

| 特性 | Orchestra | Orchestrator | Workforce |
|------|-----------|--------------|-----------|
| **规划时机** | 一次性规划 | 逐步决策 | 持续规划 |
| **执行方式** | 顺序执行 | 动态分配 | 循环执行 |
| **灵活性** | 低 | 中 | 高 |
| **复杂度** | 低 | 中 | 高 |
| **适用场景** | 简单任务链 | 对话系统 | 复杂长期任务 |
| **重新规划** | ❌ | ✅ | ✅ |
| **历史记忆** | ❌ | ✅ | ✅ |
| **成本开销** | 低 | 中 | 高 |

### 选择建议

- **Orchestra**：适用于任务明确、顺序固定的场景（如：数据处理流水线）
- **Orchestrator**：适用于需要交互和对话的场景（如：智能客服、任务助手）
- **Workforce**：适用于复杂、需要反复迭代的场景（如：软件开发、研究项目）

---

## 配置文件路径前缀详解

### Hydra 路径语法

在 YAML 配置文件中，路径前缀的语法如下：

```yaml
# @package _global_     # Hydra 全局包声明
defaults:
  - /model/base@model   # ← 这里的路径是如何解析的？
  - _self_
```

### 路径解析机制

#### 1. 基础路径

所有配置文件的**基础路径**在 `ConfigLoader` 中定义：

```python
# utu/config/loader.py
class ConfigLoader:
    config_path = "../../configs"  # ← 基础路径
    version_base = "1.3"
```

#### 2. 路径前缀映射

在 Hydra 中，路径前缀（如 `/model`）会自动映射到对应的目录：

| 配置文件中的路径 | 实际文件系统路径 | 加载方法 |
|----------------|----------------|---------|
| `/model/base` | `configs/model/base.yaml` | `load_model_config()` |
| `/tools/search` | `configs/tools/search.yaml` | `load_toolkit_config()` |
| `/agents/simple/base` | `configs/agents/simple/base.yaml` | `load_agent_config()` |

#### 3. 在代码中的定义

不同配置类型的加载有不同的路径设置：

```python
# utu/config/loader.py (第 36-48 行)
@classmethod
def load_model_config(cls, name: str = "base") -> ModelConfigs:
    """加载模型配置"""
    cfg = cls._load_config_to_dict(
        name, 
        config_path="../../configs/model"  # ← 指定 model 目录
    )
    return ModelConfigs(**cfg)

@classmethod
def load_toolkit_config(cls, name: str = "search") -> ToolkitConfig:
    """加载工具配置"""
    cfg = cls._load_config_to_dict(
        name,
        config_path="../../configs/tools"  # ← 指定 tools 目录
    )
    return ToolkitConfig(**cfg)

@classmethod
def load_agent_config(cls, name: str = "default") -> AgentConfig:
    """加载 Agent 配置"""
    if not name.startswith("agents/"):
        name = "agents/" + name
    cfg = cls._load_config_to_dict(
        name,
        config_path="../../configs"  # ← 从 configs 根目录
    )
    return AgentConfig(**cfg)
```

### 完整路径解析示例

当我们写：

```yaml
defaults:
  - /model/base@model
```

**实际发生的事情**：

1. Hydra 在 `configs/` 目录下查找配置
2. `/model/base` 被解析为 `configs/model/base.yaml`
3. `@model` 表示将配置加载到 `model` 字段
4. 最终结果等价于：

```python
{
    "model": {
        "model_provider": {...},  # 来自 configs/model/base.yaml
        "model_settings": {...},
        "model_params": {...}
    }
}
```

### 路径重命名（@ 符号）

`@` 符号用于将配置加载到特定字段：

```yaml
defaults:
  - /model/base@model                    # 加载到 model 字段
  - /model/base@planner_model            # 加载到 planner_model 字段
  - /tools/search@toolkits.search        # 加载到 toolkits.search 字段
```

### 实际目录结构

```
configs/
├── model/                    # 对应 /model/ 前缀
│   └── base.yaml            # /model/base
├── tools/                    # 对应 /tools/ 前缀
│   ├── search.yaml          # /tools/search
│   └── python_executor.yaml # /tools/python_executor
├── agents/                   # 对应 /agents/ 前缀
│   ├── simple/              # /agents/simple/
│   │   └── base.yaml        # /agents/simple/base
│   └── orchestra/           # /agents/orchestra/
│       └── base.yaml        # /agents/orchestra/base
└── eval/                     # 对应 /eval/ 前缀
    └── base.yaml            # /eval/base
```

### 常见的路径组合示例

```yaml
# 简单组合
defaults:
  - /model/base@model
  - /tools/search@toolkits.search

# 复杂组合（Orchestrator）
defaults:
  - /model/base@orchestrator_model
  - /agents/router/base@orchestrator_router
  - /agents/simple/search_agent@orchestrator_workers.SearchAgent

# 多模型配置（Workforce）
defaults:
  - /model/base@workforce_planner_model
  - /model/base@workforce_assigner_model
  - /model/base@workforce_answerer_model
```

---

## 总结

1. **三种 Agent 的区别**：
   - **Orchestra**：一次性规划，顺序执行
   - **Orchestrator**：动态决策，支持对话
   - **Workforce**：持续规划，循环执行

2. **路径前缀的定义**：
   - 在 `ConfigLoader` 类的加载方法中定义（`config_path` 参数）
   - `/model` → `configs/model/`
   - `/tools` → `configs/tools/`
   - `/agents` → `configs/agents/`

3. **路径解析流程**：
   ```
   YAML配置 → Hydra解析 → 路径映射 → 加载文件 → 合并配置
   ```

理解这些概念后，您就能更灵活地创建和组合 Agent 配置了！
