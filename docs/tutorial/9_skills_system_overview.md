# Skills 系统概述

本文档深入介绍 Youtu-Agent 中的 Skills 系统，帮助您理解如何构建和使用 Skills 来扩展 Agent 的能力。

## 目录

- [Skills 系统概览](#skills-系统概览)
- [Skills 与系统提示词的关系](#skills-与系统提示词的关系)
- [Skills 的核心概念](#skills-的核心概念)
- [Skills 文件结构](#skills-文件结构)
- [Skills 在 Youtu-Agent 中的应用](#skills-在-youtu-agent-中的应用)
- [Skills 与工具包的区别](#skills-与工具包的区别)

## Skills 系统概览

### 什么是 Skills？

Skills 是一个包含指令、脚本和资源的文件夹，Agent 可以动态发现和加载这些内容来在特定任务上表现更好。Skills 教会 Agent 如何以可重复的方式完成特定任务。

### Skills 的核心价值

1. **专业化能力**：为特定领域或任务提供专业化的指令和知识
2. **可重用性**：一次创建，多处使用
3. **模块化设计**：独立的技能模块，便于管理和维护
4. **动态加载**：Agent 可以根据需要动态加载相关技能

### Skills 系统架构

```
Skills 系统
├── SKILL.md (必需) - 技能定义文件
├── scripts/ (可选) - 相关脚本
├── resources/ (可选) - 资源文件
├── examples/ (可选) - 示例文件
└── templates/ (可选) - 模板文件
```

## Skills 与系统提示词的关系

### 传统系统提示词 vs Skills

| 特性 | 传统系统提示词 | Skills 系统 |
|------|---------------|-------------|
| **结构** | 单一长文本 | 结构化文件夹 |
| **复用性** | 难以复用 | 高度可复用 |
| **维护性** | 难以维护 | 模块化维护 |
| **扩展性** | 有限 | 高度可扩展 |
| **组织性** | 扁平化 | 层次化组织 |

### Skills 如何增强系统提示词

1. **结构化组织**：将复杂的指令分解为专门的技能模块
2. **上下文感知**：根据任务类型动态加载相关技能
3. **资源整合**：将指令、脚本、资源统一管理
4. **版本控制**：每个技能可以独立版本管理

## Skills 的核心概念

### 1. Skill 定义

每个 Skill 必须包含一个 `SKILL.md` 文件，这是技能的"入口点"：

```markdown
---
name: my-skill-name
description: 技能描述
---

# 技能名称

[技能的具体指令和指南]
```

### 2. YAML Frontmatter

Skills 使用 YAML frontmatter 定义元数据：

```yaml
---
name: skill-name          # 必需：技能名称（小写，连字符分隔）
description: 技能描述      # 必需：技能功能和用途描述
license: MIT              # 可选：许可证
allowed-tools:            # 可选：允许使用的工具列表
  - search
  - python_executor
metadata:                 # 可选：自定义元数据
  version: "1.0"
  author: "your-name"
---
```

### 3. Markdown 内容

Markdown 内容包含技能的具体指令：

```markdown
# 技能名称

## 概述
技能的主要功能和用途。

## 使用场景
- 场景1
- 场景2

## 操作指南
详细的步骤说明。

## 示例
具体的使用示例。

## 注意事项
重要的使用注意事项。
```

## Skills 文件结构

### 最小 Skills 结构

```
my-skill/
└── SKILL.md
```

### 完整 Skills 结构

```
my-skill/
├── SKILL.md              # 技能定义（必需）
├── scripts/              # 相关脚本
│   ├── setup.py
│   └── cleanup.py
├── resources/            # 资源文件
│   ├── templates/
│   ├── examples/
│   └── data/
├── docs/                 # 文档
│   ├── README.md
│   └── API.md
└── tests/                # 测试文件
    └── test_skill.py
```

### Skills 目录命名规范

- 使用小写字母和连字符：`my-skill-name`
- 避免空格和特殊字符
- 名称应该描述性强且简洁

## Skills 在 Youtu-Agent 中的应用

### 1. Agent 配置中的 Skills

在 Agent 配置中，Skills 可以作为系统提示词的补充：

```yaml
# configs/agents/simple/skilled_agent.yaml
defaults:
  - /model/base@model
  - /tools/search@toolkits.search
  - _self_

agent:
  name: skilled-agent
  instructions: |
    You are a helpful assistant with specialized skills.
    
    Available skills:
    - data-analysis: For analyzing and visualizing data
    - content-creation: For creating high-quality content
    - problem-solving: For systematic problem solving
```

### 2. Skills 加载机制

Youtu-Agent 可以通过以下方式加载 Skills：

```python
from utu.agents import SimpleAgent

# 加载带有 Skills 的 Agent
agent = SimpleAgent(config="simple/skilled_agent")

# Skills 会在 Agent 初始化时自动加载
```

### 3. Skills 与工具包的集成

Skills 可以与工具包结合使用：

```yaml
agent:
  instructions: |
    You have access to specialized skills and tools:
    
    Skills:
    - data-analysis: Use this skill when analyzing data
    - web-scraping: Use this skill when extracting web data
    
    Tools:
    - search: For web search
    - python_executor: For code execution
```

## Skills 与工具包的区别

### 工具包 (Toolkits)

- **功能**：提供可调用的函数和 API
- **用途**：执行具体的操作（搜索、计算、文件操作等）
- **接口**：函数调用接口
- **示例**：`search_tool()`, `execute_python()`

### Skills

- **功能**：提供专业化的指令和知识
- **用途**：指导 Agent 如何思考和完成任务
- **接口**：文本指令和指南
- **示例**：数据分析方法论、内容创作指南

### 协同工作

Skills 和工具包可以协同工作：

```markdown
# data-analysis skill
---
name: data-analysis
description: 数据分析技能
---

# 数据分析技能

## 分析流程
1. 数据探索：使用 python_executor 工具加载和检查数据
2. 数据清洗：识别和处理缺失值、异常值
3. 数据分析：应用适当的统计方法
4. 结果可视化：创建图表展示发现

## 工具使用
- python_executor: 用于数据处理和分析
- search: 用于查找相关分析方法
```

## Skills 系统优势

### 1. 模块化设计

- 每个技能独立开发和维护
- 可以单独测试和验证
- 便于版本管理和更新

### 2. 可重用性

- 一次创建，多处使用
- 跨项目共享技能
- 标准化最佳实践

### 3. 专业化

- 针对特定领域深度优化
- 包含领域专业知识
- 提供结构化的方法论

### 4. 可扩展性

- 易于添加新技能
- 支持技能组合
- 适应不同使用场景

## 最佳实践

### 1. 技能设计原则

- **单一职责**：每个技能专注于一个特定领域
- **清晰描述**：提供明确的功能描述和使用场景
- **结构化内容**：使用清晰的 Markdown 结构
- **包含示例**：提供具体的使用示例

### 2. 命名规范

- 使用描述性的名称
- 遵循小写-连字符格式
- 避免过于通用的名称

### 3. 文档质量

- 提供清晰的概述
- 包含详细的操作指南
- 提供丰富的示例
- 说明注意事项和限制

## 总结

Skills 系统为 Youtu-Agent 提供了强大的能力扩展机制：

✅ **模块化**：独立的技能模块，便于管理  
✅ **专业化**：针对特定领域的深度优化  
✅ **可重用**：一次创建，多处使用  
✅ **可扩展**：易于添加和组合新技能  
✅ **结构化**：清晰的文档和资源组织  

通过理解 Skills 系统，您可以：

1. 创建专业化的 Agent 技能
2. 构建可重用的知识库
3. 提高 Agent 在特定任务上的表现
4. 实现更好的系统提示词管理

下一步，您可以查看 [Skills 构建指南](./10_skills_development_guide.md) 学习如何创建自己的 Skills。
