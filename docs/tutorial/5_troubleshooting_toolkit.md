# 工具包故障排除指南

本文档帮助您解决工具包开发和使用的常见问题。

## 问题检查清单

### 1. 工具没有显示在 Agent 中

#### 检查步骤

**步骤 1**：确认工具包已注册
```bash
python -c "from utu.tools import TOOLKIT_MAP; print('my_toolkit' in TOOLKIT_MAP)"
# 应该输出: True
```

**步骤 2**：检查工具包是否在 `__init__.py` 中导入
```python
# utu/tools/__init__.py
from .my_toolkit import MyToolkit  # ← 必须有这行

TOOLKIT_MAP = {
    # ...
    "my_toolkit": MyToolkit,  # ← 必须有这行
}
```

**步骤 3**：检查配置文件名
```bash
ls configs/tools/my_toolkit.yaml
# 必须存在这个文件
```

**步骤 4**：检查配置文件内容
```yaml
# configs/tools/my_toolkit.yaml
name: my_toolkit  # ← 名称必须与 TOOLKIT_MAP 的 key 匹配
mode: builtin
activated_tools: null
```

**步骤 5**：检查 Agent 配置
```yaml
# configs/agents/simple/my_agent.yaml
defaults:
  - /model/base@model
  - /tools/my_toolkit@toolkits.my_toolkit  # ← 路径必须正确
  - _self_
```

### 2. Agent 没有遵循指令

#### 问题现象
Agent 没有按照 instructions 中的角色扮演（如"你是小黑"）

#### 解决方法

**方法 1**：增强指令的清晰度
```yaml
agent:
  name: my_agent
  instructions: "你是小黑，一个友好的助手。始终以这个身份回答问题。"
```

**方法 2**：在对话开始时明确角色
```python
# 在调用 agent 时
await agent.chat("你是小黑，请用这个角色回答")
```

### 3. Thinking 模式没有关闭

#### 问题现象
Agent 返回 `<reasoning>` 标签和思考过程

#### 解决方法

在模型设置中关闭 thinking：

```yaml
# configs/agents/simple/my_agent.yaml
defaults:
  - /model/base@model
  - _self_

agent:
  name: my_agent

model:
  model_settings:
    extra_body:
      enable_thinking: false  # ← 关闭 thinking
```

或者修改基础模型配置：

```yaml
# configs/model/base.yaml
model_settings:
  temperature: 0.3
  extra_body:
    enable_thinking: false  # ← 全局关闭
```

### 4. 工具调用失败

#### 问题现象
```
ModelBehaviorError: Tool xxx not found in agent
```

#### 解决方法

**方法 1**：检查工具是否正确注册
```python
# 测试工具包
from utu.config import ConfigLoader
from utu.tools import TOOLKIT_MAP

config = ConfigLoader.load_toolkit_config('my_toolkit')
toolkit = TOOLKIT_MAP['my_toolkit'](config)
print("Available tools:", list(toolkit.tools_map.keys()))
```

**方法 2**：添加缺失的工具
```python
@register_tool
async def missing_tool(self):
    """如果 Agent 期望某个工具，添加它"""
    pass
```

**方法 3**：修改 Agent 指令
```yaml
agent:
  instructions: "只使用实际可用的工具。可用的工具包括：get_current_time, get_weather, calculation。"
```

### 5. 重新安装后工具不生效

#### 问题现象
修改工具包后运行还是旧版本

#### 解决方法

**步骤 1**：重新安装
```bash
pip install -e . --force-reinstall
```

**步骤 2**：清除 Python 缓存
```bash
find . -type d -name __pycache__ -exec rm -r {} +
find . -name "*.pyc" -delete
```

**步骤 3**：重启 Python 进程
```bash
# 退出当前 Python 进程，重新运行
```

### 6. 配置路径错误

#### 错误现象
```
ConfigNotFoundError
```

#### 解决方法

**检查配置文件路径**：
```bash
# 确保配置文件在正确的位置
ls configs/tools/my_toolkit.yaml
ls configs/agents/simple/my_agent.yaml
```

**检查配置加载**：
```python
from utu.config import ConfigLoader

# 测试加载
try:
    config = ConfigLoader.load_agent_config('simple/my_agent')
    print("✓ Config loaded successfully")
except Exception as e:
    print(f"✗ Config load failed: {e}")
```

## 调试技巧

### 1. 启用详细日志

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 2. 检查工具列表

```python
from utu.agents import SimpleAgent

agent = SimpleAgent(config='simple/my_agent')
await agent.build()

# 检查工具
print("Tools:", [tool.name for tool in agent.tools])
```

### 3. 测试单个工具

```python
from utu.config import ConfigLoader
from utu.tools import TOOLKIT_MAP

config = ConfigLoader.load_toolkit_config('my_toolkit')
toolkit = TOOLKIT_MAP['my_toolkit'](config)

# 测试工具
result = await toolkit.call_tool('get_current_time', {})
print(result)
```

## 常见错误信息及解决方案

### 错误 1: `ModuleNotFoundError`
```
ModuleNotFoundError: No module named 'utu.tools.my_toolkit'
```
**解决**：检查工具包文件是否存在，并重新安装：
```bash
pip install -e .
```

### 错误 2: `KeyError: 'my_toolkit'`
```
KeyError: 'my_toolkit'
```
**解决**：检查 `TOOLKIT_MAP` 中是否有该键，检查配置文件中的名称

### 错误 3: `AssertionError` 配置激活工具
```
AssertionError: Error config activated tools
```
**解决**：检查 `activated_tools` 中列出的工具是否都存在：
```yaml
activated_tools: ["tool1", "tool2"]  # 这些工具必须存在
```

## 完整的调试流程

```bash
# 1. 检查工具包注册
python -c "from utu.tools import TOOLKIT_MAP; print(TOOLKIT_MAP.keys())"

# 2. 检查工具加载
python -c "from utu.config import ConfigLoader; from utu.tools import TOOLKIT_MAP; config = ConfigLoader.load_toolkit_config('my_toolkit'); toolkit = TOOLKIT_MAP['my_toolkit'](config); print(toolkit.tools_map.keys())"

# 3. 测试 Agent 加载
python -c "from utu.config import ConfigLoader; config = ConfigLoader.load_agent_config('simple/my_agent'); print(config.toolkits)"

# 4. 运行 Agent
uv run python scripts/cli_chat.py --config simple/my_agent
```

## 验证修复

修复后，使用以下命令验证：

```bash
# 1. 语法检查
python -m py_compile utu/tools/my_toolkit.py

# 2. 导入测试
python -c "from utu.tools import MyToolkit; print('✓ Import OK')"

# 3. 配置加载
python -c "from utu.config import ConfigLoader; ConfigLoader.load_agent_config('simple/my_agent'); print('✓ Config OK')"

# 4. 运行测试
uv run python scripts/cli_chat.py --config simple/my_agent
```

## 快速参考

### 工具包开发检查清单

- [ ] 工具包类继承 `AsyncBaseToolkit`
- [ ] 工具方法使用 `@register_tool` 装饰器
- [ ] 在 `utu/tools/__init__.py` 中导入并注册
- [ ] 创建配置文件 `configs/tools/my_toolkit.yaml`
- [ ] 在 Agent 配置中引用工具包
- [ ] 运行 `pip install -e .` 重新安装
- [ ] 测试工具包加载和功能

### Agent 配置检查清单

- [ ] 配置文件名正确
- [ ] `defaults` 路径正确
- [ ] Agent 名称和指令已设置
- [ ] 工具包正确引用
- [ ] 模型设置正确（如需关闭 thinking）

## 获取帮助

如果以上方法都无法解决问题：

1. 查看日志输出中的错误信息
2. 检查 Python 版本兼容性
3. 确认所有依赖已安装
4. 查看项目 Issues 或文档

祝您调试顺利！🚀
