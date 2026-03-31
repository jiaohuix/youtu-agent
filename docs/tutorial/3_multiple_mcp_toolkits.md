# 配置多个 MCP 工具包

本文档展示如何在 Youtu-Agent 中配置多个 MCP 工具包，包括多个 SSE 连接。

## 总结

- `toolkits` 是字典，支持多个工具包
- 每个工具包需要唯一的键名
- 可以混合使用不同类型的传输方式
- SSE 配置需要提供正确的 URL
- 支持同时使用 MCP 和内置工具包

## 故障排除

### 错误：Tool xxx not found in agent

**问题**：Agent 试图调用不存在的工具

**原因**：
1. Agent 的指令（instructions）中包含了对不存在工具的引用
2. LLM 假设某些工具存在但实际上没有配置

**解决方法**：
1. 修改 Agent 指令，明确说明只能使用实际可用的工具：
```yaml
agent:
    name: my_agent
    instructions: "Use the available tools to answer questions. Only use tools that are actually available in the toolkits."
```

2. 使用 `activated_tools` 明确指定可用工具：
```yaml
toolkits:
  my_toolkit:
    activated_tools: ["tool1", "tool2"]  # 明确指定可用的工具
```

### SSE 连接错误

**问题**：运行时报 `RuntimeError: Attempted to exit cancel scope in a different task`

**原因**：SSE 连接的异步资源管理问题

**解决方法**：
1. 检查 MCP 服务器是否正常运行
2. 检查 URL 是否正确
3. 确保有正确的网络连接

### 工具包加载失败

**问题**：工具包没有被正确加载

**解决方法**：
```python
from utu.config import ConfigLoader

# 加载配置并检查工具包
config = ConfigLoader.load_agent_config("your_config.yaml")
print(f"Loaded {len(config.toolkits)} toolkits:")
for name, toolkit in config.toolkits.items():
    print(f"  - {name}: {toolkit.name}")
```
