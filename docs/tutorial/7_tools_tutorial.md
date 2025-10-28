# 工具包使用教程和功能详解

本文档详细介绍 youtu-agent 项目中所有内置工具包的功能、设计理念和使用方法，按重要性排序。

## 目录

- [1. 核心工具包 (Tier 1)](#1-核心工具包-tier-1)
- [2. 开发工具包 (Tier 2)](#2-开发工具包-tier-2)
- [3. 专业工具包 (Tier 3)](#3-专业工具包-tier-3)
- [4. 辅助工具包 (Tier 4)](#4-辅助工具包-tier-4)
- [5. 工具包配置指南](#5-工具包配置指南)
- [6. 最佳实践](#6-最佳实践)

## 1. 核心工具包 (Tier 1)

### 1.1 Memory Toolkit (memory_simple) ⭐⭐⭐⭐⭐

**重要性**: 最高 - Agent 的"大脑"，实现跨会话记忆

**功能**:
- 持久化存储用户上下文、任务状态、代码上下文
- 支持读取、写入、编辑操作
- 提供安全警告机制

**核心方法**:
```python
@register_tool
async def simple_memory(
    self, 
    action: Literal["read", "write", "edit"], 
    content: str = "", 
    old_string: str = "", 
    new_string: str = ""
) -> str
```

**使用场景**:
- 存储用户需求和偏好
- 记录任务进度和状态
- 保存代码上下文和依赖信息
- 跨会话信息连续性

**配置示例**:
```yaml
# configs/tools/memory.yaml
name: memory_simple
mode: builtin
activated_tools: null
config:
  # 内存工具无需额外配置
```

### 1.2 Search Toolkit (search) ⭐⭐⭐⭐⭐

**重要性**: 最高 - 信息获取的核心工具

**功能**:
- 支持多种搜索引擎 (Google, Jina, Baidu, DuckDuckGo)
- 网页内容抓取和问答
- 智能链接提取

**核心方法**:
```python
@register_tool
async def search(self, query: str, num_results: int = 5) -> dict

@register_tool
async def web_qa(self, url: str, query: str) -> str
```

**搜索引擎支持**:
- Google: 最全面的搜索结果
- Jina: 专业搜索 API
- Baidu: 中文搜索优化
- DuckDuckGo: 隐私保护搜索

**配置示例**:
```yaml
# configs/tools/search.yaml
name: search
mode: builtin
activated_tools: null
config:
  search_engine: google
  crawl_engine: jina
  summary_token_limit: 1000
config_llm:
  model_provider:
    type: openai
    model: gpt-4o-mini
```

### 1.3 Python Executor Toolkit (python_executor) ⭐⭐⭐⭐⭐

**重要性**: 最高 - 代码执行的核心工具

**功能**:
- 沙盒化 Python 代码执行
- 支持 matplotlib 图表生成
- 文件输出管理
- 异步执行和超时控制

**核心方法**:
```python
@register_tool
async def execute_python_code(self, code: str, timeout: int = 30) -> dict
```

**特性**:
- 独立工作空间
- 自动清理 ANSI 转义序列
- 图表自动保存为 PNG
- 错误追踪和异常处理

**配置示例**:
```yaml
# configs/tools/python_executor.yaml
name: python_executor
mode: builtin
activated_tools: null
config:
  workspace_root: /tmp/utu/python_executor
```

## 2. 开发工具包 (Tier 2)

### 2.1 File Edit Toolkit (file_edit) ⭐⭐⭐⭐

**重要性**: 高 - 文件操作的核心工具

**功能**:
- 文件读写操作
- 基于 diff 的精确编辑
- 文件名安全化处理
- 自动备份机制

**核心方法**:
```python
@register_tool
async def read_file(self, path: str) -> str

@register_tool
async def write_file(self, path: str, file_text: str) -> str

@register_tool
async def edit_file(self, path: str, diff: str) -> str
```

**编辑格式**:
```
<<<<<<< SEARCH
[要查找的确切内容]
=======
[替换为的新内容]
>>>>>>> REPLACE
```

**配置示例**:
```yaml
# configs/tools/file_edit.yaml
name: file_edit
mode: builtin
activated_tools: null
config:
  workspace_root: /tmp/utu/file_edit
  default_encoding: utf-8
  backup_enabled: true
```

### 2.2 Bash Toolkit (bash) ⭐⭐⭐⭐

**重要性**: 高 - 系统命令执行工具

**功能**:
- 持久化 bash shell 环境
- 命令过滤和安全检查
- 工作空间管理
- 跨平台支持 (Linux/Windows)

**核心方法**:
```python
@register_tool
async def run_bash(self, command: str) -> str
```

**安全特性**:
- 禁止危险命令 (git init, git commit, git add)
- 命令超时控制
- 输出清理和格式化

**配置示例**:
```yaml
# configs/tools/bash.yaml
name: bash
mode: builtin
activated_tools: null
config:
  workspace_root: /tmp/utu/bash
  timeout: 60
```

### 2.3 Document Toolkit (document) ⭐⭐⭐⭐

**重要性**: 高 - 文档处理和分析工具

**功能**:
- 支持多种文档格式 (PDF, DOCX, PPTX, XLSX)
- 文档内容解析和问答
- 智能摘要生成
- URL 和本地文件支持

**核心方法**:
```python
@register_tool
async def document_qa(self, document_path: str, question: str | None = None) -> str
```

**解析器支持**:
- Chunkr: 专业文档解析
- PyMuPDF: PDF 专用解析

**配置示例**:
```yaml
# configs/tools/document.yaml
name: document
mode: builtin
activated_tools: null
config:
  parser: chunkr
  text_limit: 100000
config_llm:
  model_provider:
    type: openai
    model: gpt-4o-mini
```

## 3. 专业工具包 (Tier 3)

### 3.1 GitHub Toolkit (github) ⭐⭐⭐

**重要性**: 中 - 代码仓库信息获取

**功能**:
- GitHub 仓库信息查询
- 星标、分支、许可证信息
- 创建和更新时间

**核心方法**:
```python
@register_tool
async def get_repo_info(self, github_url) -> dict
```

**配置要求**:
```bash
export GITHUB_TOKEN=your_github_token
```

### 3.2 Arxiv Toolkit (arxiv) ⭐⭐⭐

**重要性**: 中 - 学术论文搜索

**功能**:
- Arxiv 论文搜索
- 学术文献信息获取
- 论文摘要和元数据

### 3.3 Wikipedia Toolkit (wikipedia) ⭐⭐⭐

**重要性**: 中 - 百科知识查询

**功能**:
- Wikipedia 内容搜索
- 百科条目信息获取
- 多语言支持

### 3.4 Serper Toolkit (serper) ⭐⭐⭐

**重要性**: 中 - 专业搜索 API

**功能**:
- Serper.dev 搜索 API
- 高质量搜索结果
- 结构化数据返回

## 4. 辅助工具包 (Tier 4)

### 4.1 Image Toolkit (image) ⭐⭐

**重要性**: 低 - 图像处理和分析

**功能**:
- 图像内容分析
- 图像描述生成
- 多格式图像支持

### 4.2 Video Toolkit (video) ⭐⭐

**重要性**: 低 - 视频处理和分析

**功能**:
- 视频内容分析
- 视频摘要生成
- 关键帧提取

### 4.3 Audio Toolkit (audio) ⭐⭐

**重要性**: 低 - 音频处理和分析

**功能**:
- 音频内容分析
- 语音转文本
- 音频摘要生成

### 4.4 Tabular Data Toolkit (tabular) ⭐⭐

**重要性**: 低 - 表格数据处理

**功能**:
- CSV/Excel 文件处理
- 数据分析和可视化
- 统计信息生成

### 4.5 Codesnip Toolkit (codesnip) ⭐⭐

**重要性**: 低 - 代码片段管理

**功能**:
- 代码片段存储
- 代码模板管理
- 代码复用

### 4.6 User Interaction Toolkit (user_interaction) ⭐⭐

**重要性**: 低 - 用户交互工具

**功能**:
- 用户输入收集
- 交互式对话
- 用户反馈处理

## 5. 工具包配置指南

### 5.1 基础配置结构

```yaml
# configs/tools/tool_name.yaml
name: tool_name
mode: builtin  # 或 mcp
activated_tools: null  # 或指定工具列表
config:
  # 工具特定配置
config_llm:  # 可选，LLM 配置
  model_provider:
    type: openai
    model: gpt-4o-mini
```

### 5.2 Agent 中配置工具包

```yaml
# configs/agents/simple/my_agent.yaml
# @package _global_
defaults:
  - /model/base@model
  - /tools/memory_simple@toolkits.memory
  - /tools/search@toolkits.search
  - /tools/python_executor@toolkits.python_executor
  - _self_

agent:
  name: my_agent
  instructions: "你是一个多功能的助手"

toolkits:
  memory:
    name: memory_simple
    mode: builtin
    activated_tools: null
  
  search:
    name: search
    mode: builtin
    activated_tools: null
    config:
      search_engine: google
  
  python_executor:
    name: python_executor
    mode: builtin
    activated_tools: null
```

### 5.3 环境变量配置

```bash
# 必需的环境变量
export UTU_LLM_TYPE=openai
export UTU_LLM_MODEL=gpt-4o-mini
export UTU_LLM_API_KEY=your_api_key

# 可选的环境变量
export GITHUB_TOKEN=your_github_token
export SERPER_API_KEY=your_serper_key
export JINA_API_KEY=your_jina_key
```

## 6. 最佳实践

### 6.1 工具包选择策略

**核心组合** (推荐):
```yaml
toolkits:
  memory: memory_simple      # 记忆管理
  search: search             # 信息搜索
  python_executor: python_executor  # 代码执行
  file_edit: file_edit      # 文件操作
```

**开发组合**:
```yaml
toolkits:
  memory: memory_simple
  search: search
  python_executor: python_executor
  file_edit: file_edit
  bash: bash
  github: github
```

**数据分析组合**:
```yaml
toolkits:
  memory: memory_simple
  python_executor: python_executor
  tabular: tabular
  document: document
```

### 6.2 工具使用原则

1. **优先使用核心工具**: Memory → Search → Python Executor
2. **按需添加专业工具**: 根据任务类型选择
3. **避免工具冲突**: 不要同时使用功能重复的工具
4. **合理配置超时**: 根据任务复杂度设置超时时间

### 6.3 性能优化

```yaml
# 优化配置示例
toolkits:
  search:
    config:
      summary_token_limit: 500  # 减少 token 使用
  python_executor:
    config:
      timeout: 60  # 设置合理超时
  document:
    config:
      text_limit: 50000  # 限制文档长度
```

### 6.4 安全考虑

1. **文件操作**: 使用工作空间隔离
2. **代码执行**: 沙盒环境执行
3. **网络请求**: 限制访问范围
4. **敏感信息**: 使用环境变量存储

## 总结

工具包是 youtu-agent 的核心能力，按重要性分为四个层级：

1. **Tier 1 (核心)**: Memory, Search, Python Executor
2. **Tier 2 (开发)**: File Edit, Bash, Document
3. **Tier 3 (专业)**: GitHub, Arxiv, Wikipedia, Serper
4. **Tier 4 (辅助)**: Image, Video, Audio, Tabular, Codesnip, User Interaction

建议从核心工具包开始，根据具体需求逐步添加专业工具包，构建适合自己使用场景的工具组合。
