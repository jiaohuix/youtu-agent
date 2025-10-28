# Context 和 Environment 完整教程

## 📋 目录
1. [核心概念](#核心概念)
2. [Context Manager 详解](#context-manager-详解)
3. [Environment 详解](#environment-详解)
4. [动态修改配置](#动态修改配置)
5. [Chat 服务集成示例](#chat-服务集成示例)
6. [实际使用场景](#实际使用场景)
7. [最佳实践](#最佳实践)

---

## 🎯 核心概念

### Context Manager 和 Environment 的关系

```mermaid
graph TD
    A[用户输入] --> B[Agent.run_streamed]
    B --> C[UTUAgentRunner]
    C --> D[context_manager.preprocess]
    D --> E[env.get_state]
    E --> F[状态注入到输入]
    F --> G[发送给 LLM]
    G --> H[LLM 响应]
```

**核心作用**：
- **Context Manager**：负责预处理输入，决定如何修改对话内容
- **Environment**：提供环境状态信息，如用户信息、工作空间、浏览器状态等
- **协同工作**：Context Manager 调用 Environment 获取状态，然后注入到对话中

---

## 🔧 Context Manager 详解

### 1. 现有实现

#### **DummyContextManager（默认）**
```python
class DummyContextManager(BaseContextManager):
    def preprocess(self, input, run_context=None):
        # 简单返回输入，不做任何处理
        return input
```

#### **EnvContextManager（环境状态注入）**
```python
class EnvContextManager(BaseContextManager):
    def preprocess(self, input, run_context=None):
        if run_context is None or run_context.context.get("env", None) is None:
            return input
        env: BaseEnv = run_context.context["env"]
        env_state = env.get_state()
        if env_state:
            input = copy.deepcopy(input)
            input.append(EasyInputMessageParam(content=env_state, role="user"))
        return input
```

### 2. 自定义 Context Manager

```python
from utu.context.base_context_manager import BaseContextManager
from agents import RunContextWrapper, TContext, TResponseInputItem
from openai.types.responses import EasyInputMessageParam

class CustomContextManager(BaseContextManager):
    def __init__(self, config: dict = None):
        self.config = config or {}
    
    def preprocess(self, input: str | list[TResponseInputItem], run_context: RunContextWrapper[TContext] = None) -> str | list[TResponseInputItem]:
        # 添加自定义上下文信息
        custom_context = f"""
<自定义上下文>
当前时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
用户ID：{self.config.get('user_id', '未知')}
会话ID：{self.config.get('session_id', '未知')}
</自定义上下文>
"""
        
        if isinstance(input, list):
            input = copy.deepcopy(input)
            input.append(EasyInputMessageParam(content=custom_context, role="user"))
        else:
            input = input + "\n" + custom_context
        
        return input
```

---

## 🌍 Environment 详解

### 1. 现有环境类型

#### **BasicEnv（基础环境）**
```python
class BasicEnv(BaseEnv):
    def get_state(self) -> str:
        return ""  # 返回空状态
```

#### **ShellLocalEnv（本地Shell环境）**
```python
class ShellLocalEnv(BaseEnv):
    def get_state(self) -> str:
        env_strs = [
            f"Time: {self.get_time()}",
            f"Workspace: {self.workspace}",
        ]
        sp_prefix = TEMPLATE.format(env="\n".join(env_strs))
        return sp_prefix
```

#### **BrowserTioneEnv（浏览器环境）**
```python
class BrowserTioneEnv(BaseEnv):
    def get_state(self) -> str:
        # 返回浏览器状态信息
        return self.browser_state
```

### 2. 自定义 Environment（理论示例）

```python
# 这是一个理论示例，展示如何创建自定义环境
from utu.env.base_env import BaseEnv
from agents import Tool
from typing import Dict, Any

class CustomerServiceEnv(BaseEnv):
    """客服环境，支持动态用户信息"""
    
    def __init__(self, config: dict):
        self.config = config
        self.user_info = config.get("user_info", {})
        self.current_flow = config.get("current_flow", None)
        self.session_data = config.get("session_data", {})
        self.session_start_time = datetime.now()
        
    def get_state(self) -> str:
        """获取当前环境状态"""
        state_text = f"""
<环境状态>
用户：{self.user_info.get('name', '未知')}
用户ID：{self.user_info.get('user_id', '未知')}
用户角色：{self.user_info.get('role', '普通用户')}
当前流程：{self.current_flow or '无'}
会话数据：{json.dumps(self.session_data, ensure_ascii=False)}
会话开始时间：{self.session_start_time.strftime("%Y-%m-%d %H:%M:%S")}
</环境状态>
"""
        return state_text.strip()
    
    def update_user_info(self, **kwargs):
        """动态更新用户信息"""
        self.user_info.update(kwargs)
    
    def set_current_flow(self, flow_name: str):
        """设置当前流程"""
        self.current_flow = flow_name
    
    def update_session_data(self, **kwargs):
        """动态更新会话数据"""
        self.session_data.update(kwargs)
    
    async def get_tools(self) -> list[Tool]:
        """获取环境工具"""
        return []
```

**注意**：要使用自定义环境，需要：
1. 在 `utu/env/__init__.py` 中添加对应的 case
2. 导入自定义环境类
3. 在配置文件中指定环境名称

---

## 🔄 动态修改配置

### 1. 运行时动态修改 Environment

```python
from utu.agents import SimpleAgent
from utu.config import AgentConfig

# 创建 Agent
agent = SimpleAgent(config="path/to/config.yaml")

# 获取环境实例
env = agent.env

# 动态修改环境状态
if hasattr(env, 'update_user_info'):
    env.update_user_info(
        name="张三",
        user_id="zhang_san_001",
        role="VIP用户"
    )

if hasattr(env, 'set_current_flow'):
    env.set_current_flow("schedule_inquiry")

if hasattr(env, 'update_session_data'):
    env.update_session_data(
        last_action="查询排班",
        preferred_time="上午",
        location="曹家渡社区"
    )
```

### 2. 动态修改 Context Manager

```python
# 创建自定义 Context Manager
custom_context_manager = CustomContextManager({
    'user_id': 'zhang_san_001',
    'session_id': 'session_12345'
})

# 替换默认的 Context Manager
agent.context_manager = custom_context_manager
```

---

## 💬 Chat 服务集成示例

### 1. 完整的 Chat 服务实现（理论示例）

```python
# 这是一个理论示例，展示如何实现 Chat 服务
import asyncio
import json
from datetime import datetime
from typing import Dict, Any, Optional
from utu.agents import SimpleAgent
from utu.config import AgentConfig

class ChatService:
    """Chat 服务，支持动态数据传递"""
    
    def __init__(self, agent_config_path: str):
        self.agent_config_path = agent_config_path
        self.agent: Optional[SimpleAgent] = None
        self.session_data: Dict[str, Any] = {}
        
    async def initialize(self):
        """初始化 Agent"""
        self.agent = SimpleAgent(config=self.agent_config_path)
        await self.agent.build()
        
    async def chat(self, query: str, data: Dict[str, Any] = None) -> str:
        """
        Chat 接口
        
        Args:
            query: 用户查询
            data: 额外数据字典，包含用户信息、会话状态等
        """
        if not self.agent:
            await self.initialize()
        
        # 处理额外数据
        if data:
            await self._update_environment(data)
        
        # 执行对话
        recorder = await self.agent.run(query)
        result = recorder.get_run_result()
        
        # 提取响应
        response = ""
        for item in result.new_items:
            if hasattr(item, 'content'):
                response += item.content
        
        return response
    
    async def _update_environment(self, data: Dict[str, Any]):
        """动态更新环境状态"""
        env = self.agent.env
        
        # 更新用户信息
        if 'user_info' in data:
            if hasattr(env, 'update_user_info'):
                env.update_user_info(**data['user_info'])
        
        # 更新当前流程
        if 'current_flow' in data:
            if hasattr(env, 'set_current_flow'):
                env.set_current_flow(data['current_flow'])
        
        # 更新会话数据
        if 'session_data' in data:
            if hasattr(env, 'update_session_data'):
                env.update_session_data(**data['session_data'])
        
        # 更新其他自定义字段
        for key, value in data.items():
            if key not in ['user_info', 'current_flow', 'session_data']:
                if hasattr(env, 'update_session_data'):
                    env.update_session_data(**{key: value})
```

**注意**：这是一个理论示例，实际使用时需要：
1. 确保环境支持动态更新方法
2. 处理环境更新可能出现的异常
3. 根据实际需求调整数据传递格式

### 2. 使用示例

```python
# 创建 Chat 服务
chat_service = ChatService("configs/agents/examples/customer_service.yaml")

# 初始化
await chat_service.initialize()

# 第一次对话
response1 = await chat_service.chat(
    query="明天正常上班吗？",
    data={
        "user_info": {
            "name": "张三",
            "user_id": "zhang_san_001",
            "role": "VIP用户"
        },
        "current_flow": "schedule_inquiry",
        "session_data": {
            "last_action": "查询排班",
            "preferred_time": "上午"
        }
    }
)

# 第二次对话（保持上下文）
response2 = await chat_service.chat(
    query="我想了解曹家渡社区的情况",
    data={
        "session_data": {
            "location": "曹家渡社区",
            "inquiry_type": "机构信息"
        }
    }
)
```

### 3. 配置文件示例（理论配置）

```yaml
# configs/agents/examples/customer_service.yaml
# @package _global_
defaults:
  - /model/base@model
  - /tools/memory_simple@toolkits.memory_simple
  - /tools/user_interaction@toolkits.user_interaction
  - _self_

agent:
  name: customer_service_agent
  instructions: |-
    你是专业的客服助手，负责处理医疗相关的咨询问题。
    
    ## 工作流程：
    1. 读取环境状态，了解用户信息和当前流程
    2. 根据用户问题执行相应的客服流程
    3. 使用记忆工具保存重要信息
    4. 使用用户交互工具进行引导

env:
  name: customer_service  # 自定义环境
  config:
    user_info: {}
    current_flow: null
    session_data: {}

context_manager:
  name: env  # 使用环境状态注入
```

**注意**：这是一个理论配置示例，实际使用时需要：
1. 确保自定义环境已经正确实现
2. 根据实际需求调整工具配置
3. 测试环境状态注入是否正常工作

---

## 🎯 实际使用场景

### 1. 客服系统

**场景**：医疗客服，需要识别用户身份和当前流程

```python
# 用户登录后
data = {
    "user_info": {
        "name": "张三",
        "user_id": "zhang_san_001",
        "role": "VIP用户",
        "phone": "13800138000"
    },
    "current_flow": "schedule_inquiry",
    "session_data": {
        "last_action": "查询排班",
        "preferred_time": "上午",
        "location": "曹家渡社区"
    }
}

response = await chat_service.chat("明天正常上班吗？", data)
```

### 2. 代码执行环境

**场景**：代码助手，需要知道当前工作目录和文件状态

```python
# 代码执行环境
data = {
    "workspace": "/home/user/project",
    "current_file": "main.py",
    "git_branch": "main",
    "python_version": "3.9"
}

response = await chat_service.chat("帮我优化这个函数", data)
```

### 3. 浏览器自动化

**场景**：网页操作助手，需要知道当前页面状态

```python
# 浏览器环境
data = {
    "current_url": "https://example.com",
    "page_title": "Example Page",
    "user_logged_in": True,
    "current_tab": 1
}

response = await chat_service.chat("帮我填写表单", data)
```

---

## 📚 UTU 中所有 Context 和 Env 使用教程

### 1. Context Manager 类型

| 类型 | 作用 | 使用场景 |
|------|------|----------|
| `DummyContextManager` | 默认实现，不做任何处理 | 简单对话，不需要上下文 |
| `EnvContextManager` | 注入环境状态到对话中 | 需要环境感知的场景 |

### 2. Environment 类型

| 类型 | 作用 | 使用场景 |
|------|------|----------|
| `BasicEnv` | 基础环境，无状态 | 简单对话 |
| `ShellLocalEnv` | 本地Shell环境 | 代码执行、文件操作 |
| `BrowserEnv` | Docker浏览器环境 | 网页自动化 |
| `BrowserTioneEnv` | Tione浏览器环境 | 云端浏览器操作 |

### 3. 配置方式

```yaml
# 基础配置
env:
  name: shell_local
  config:
    workspace: "/path/to/workspace"

context_manager:
  name: env
```

### 4. 核心作用总结

#### **Context Manager 核心作用**：
- **输入预处理**：在发送给 LLM 前修改输入内容
- **状态注入**：将环境状态注入到对话中
- **上下文管理**：管理运行时的上下文信息

#### **Environment 核心作用**：
- **状态提供**：提供当前环境的状态信息
- **工具管理**：管理环境相关的工具
- **生命周期**：管理环境的构建和清理

---

## 🚀 最佳实践

### 1. 环境设计原则

- **单一职责**：每个环境只负责一种类型的状态
- **状态清晰**：状态信息要清晰易懂
- **动态更新**：支持运行时动态修改状态

### 2. Context Manager 设计原则

- **轻量级**：避免复杂的处理逻辑
- **可扩展**：支持自定义扩展
- **透明性**：不影响原有的对话流程

### 3. 使用建议

- **选择合适的环境**：根据场景选择合适的环境类型
- **合理使用状态**：不要注入过多无关的状态信息
- **动态更新**：根据对话进展动态更新状态
- **错误处理**：做好环境初始化和清理的错误处理

---

## 📝 总结

Context Manager 和 Environment 是 UTU 中重要的上下文管理系统：

1. **Context Manager** 负责预处理输入，决定如何修改对话内容
2. **Environment** 提供环境状态信息，如用户信息、工作空间、浏览器状态等
3. **协同工作** 实现环境感知的智能对话
4. **动态修改** 支持运行时更新环境状态
5. **灵活扩展** 支持自定义 Context Manager 和 Environment

通过合理使用这两个系统，可以实现更加智能和上下文感知的 AI Agent。
