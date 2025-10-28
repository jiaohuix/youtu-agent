# 客服工具包设计

## 1. 客服工具包架构

```python
class CustomerServiceToolkit(AsyncBaseToolkit):
    """客服专用工具包"""
    
    def __init__(self, config: ToolkitConfig = None):
        super().__init__(config)
        self.knowledge_base_path = config.config.get("knowledge_base_path", "./knowledge_base")
        self.current_flow = None
        self.flow_state = {}
    
    @register_tool
    async def start_service_flow(self, issue_type: str) -> str:
        """开始客服流程"""
        pass
    
    @register_tool
    async def get_response_template(self, scenario: str) -> str:
        """获取话术模板"""
        pass
    
    @register_tool
    async def update_flow_state(self, step: str, user_response: str) -> str:
        """更新流程状态"""
        pass
    
    @register_tool
    async def get_next_question(self, current_step: str) -> str:
        """获取下一个问题"""
        pass
```

## 2. 知识库结构设计

### 2.1 话术知识库文件结构

```
knowledge_base/
├── appointment_issues/
│   ├── payment_failed.yaml
│   ├── system_error.yaml
│   └── time_conflict.yaml
├── general_responses/
│   ├── greetings.yaml
│   ├── apologies.yaml
│   └── confirmations.yaml
└── flow_templates/
    ├── appointment_flow.yaml
    └── refund_flow.yaml
```

### 2.2 预约失败话术模板

```yaml
# knowledge_base/appointment_issues/payment_failed.yaml
scenario: "payment_failed"
title: "预约缴费失败处理流程"

flow:
  step_1:
    question: "请问您的缴费失败是发生在什么时候？"
    options:
      - "今天"
      - "昨天"
      - "更早"
    next_step: "step_2"
  
  step_2:
    question: "请选择您的具体情况："
    conditions:
      today:
        question: "今天缴费时是否看到错误提示？"
        options:
          - "有错误提示"
          - "没有错误提示"
          - "页面卡住"
        next_step: "step_3_today"
      yesterday:
        question: "昨天缴费失败后您有重试吗？"
        options:
          - "重试了，还是失败"
          - "没有重试"
          - "重试成功了"
        next_step: "step_3_yesterday"
  
  step_3_today:
    question: "请告诉我具体的错误提示内容"
    type: "text_input"
    next_step: "solution"
  
  step_3_yesterday:
    question: "您希望如何处理？"
    options:
      - "重新预约"
      - "申请退款"
      - "联系技术支持"
    next_step: "solution"

solutions:
  error_with_message:
    template: "根据您提供的错误信息，这可能是{error_type}问题。建议您：\n1. {solution_1}\n2. {solution_2}\n3. 如果问题持续，请联系技术支持"
  
  no_error_message:
    template: "没有错误提示可能是网络问题，建议您：\n1. 检查网络连接\n2. 清除浏览器缓存\n3. 重新尝试缴费"
  
  page_stuck:
    template: "页面卡住通常是浏览器问题，建议您：\n1. 刷新页面\n2. 更换浏览器\n3. 使用手机端尝试"
```

## 3. 客服 Agent 配置

```yaml
# configs/agents/customer_service_agent.yaml
# @package _global_
defaults:
  - /model/base@model
  - /tools/memory_simple@toolkits.memory
  - /tools/user_interaction@toolkits.user_interaction
  - /tools/file_edit@toolkits.file_edit
  - _self_

agent:
  name: customer_service_agent
  instructions: |-
    你是专业的客服助手，具备以下能力：
    
    ## 核心工作流程：
    
    ### 1. 问题识别和分类
    当用户描述问题时，首先：
    1. 调用 `simple_memory(action="read")` 读取知识库
    2. 识别问题类型（预约失败、退款、技术支持等）
    3. 调用 `file_edit(read_file, "knowledge_base/{issue_type}.yaml")` 读取对应话术
    
    ### 2. 流程启动
    根据问题类型启动相应的处理流程：
    - 预约失败 → 启动预约处理流程
    - 退款申请 → 启动退款处理流程
    - 技术支持 → 启动技术支持流程
    
    ### 3. 对话管理
    使用 `ask_user` 工具询问用户：
    - 提供明确的选项
    - 根据用户回答更新流程状态
    - 调用 `simple_memory(action="edit")` 记录当前状态
    
    ### 4. 解决方案提供
    根据用户回答和流程状态：
    - 从知识库中选择合适的解决方案
    - 个性化调整回复内容
    - 记录处理结果
    
    ## 话术使用原则：
    1. **标准化**：优先使用知识库中的标准话术
    2. **个性化**：根据具体情况调整细节
    3. **完整性**：确保提供完整的解决方案
    4. **友好性**：保持专业友好的语调
    
    ## 示例对话流程：
    用户："我的预约缴费失败了"
    你的行动：
    1. simple_memory(action="read") - 读取当前状态
    2. file_edit(read_file, "knowledge_base/appointment_issues/payment_failed.yaml") - 读取话术
    3. ask_user("请问您的缴费失败是发生在什么时候？\nA. 今天\nB. 昨天\nC. 更早") - 询问用户
    4. simple_memory(action="edit", old_string="状态：等待", new_string="状态：询问时间") - 更新状态
    5. 根据用户回答继续下一步流程

toolkits:
  memory:
    name: memory_simple
    mode: builtin
    activated_tools: null
  
  user_interaction:
    name: user_interaction
    mode: builtin
    activated_tools: null
  
  file_edit:
    name: file_edit
    mode: builtin
    activated_tools: null
    config:
      workspace_root: ./knowledge_base
```

## 4. 实际使用示例

### 4.1 预约失败处理流程

```python
# 用户输入："我的预约缴费失败了"

# Agent 行动：
# 1. 读取知识库
knowledge = await file_edit.read_file("appointment_issues/payment_failed.yaml")

# 2. 启动流程
await simple_memory(action="write", content="""
当前流程：预约缴费失败处理
步骤：step_1
状态：询问时间
""")

# 3. 询问用户
response = await ask_user("请问您的缴费失败是发生在什么时候？\nA. 今天\nB. 昨天\nC. 更早")

# 4. 根据回答继续
if response == "今天":
    await simple_memory(action="edit", old_string="步骤：step_1", new_string="步骤：step_2_today")
    next_question = await ask_user("今天缴费时是否看到错误提示？\nA. 有错误提示\nB. 没有错误提示\nC. 页面卡住")
elif response == "昨天":
    await simple_memory(action="edit", old_string="步骤：step_1", new_string="步骤：step_2_yesterday")
    next_question = await ask_user("昨天缴费失败后您有重试吗？\nA. 重试了，还是失败\nB. 没有重试\nC. 重试成功了")
```

### 4.2 知识库更新

```python
# 当发现新的问题类型时，可以动态更新知识库
new_template = """
scenario: "new_issue_type"
title: "新问题处理流程"
flow:
  step_1:
    question: "请描述您遇到的具体问题"
    type: "text_input"
    next_step: "solution"
"""

await file_edit.write_file("appointment_issues/new_issue.yaml", new_template)
```

## 5. 优势分析

### 5.1 相比传统方案的优势

| 特性 | 传统工作流 | 本方案 | 优势 |
|------|------------|--------|------|
| **配置复杂度** | 高（需要复杂流程配置） | 中（YAML文件配置） | 更简单 |
| **灵活性** | 低（固定流程） | 高（AI动态调整） | 更灵活 |
| **维护成本** | 高（需要技术人员） | 低（业务人员可维护） | 更低 |
| **扩展性** | 差（需要重新配置） | 好（添加YAML文件） | 更好 |
| **个性化** | 差（标准化回复） | 好（AI个性化调整） | 更好 |

### 5.2 适用场景

✅ **适合的场景**：
- 客服咨询处理
- 技术支持流程
- 订单问题处理
- 退款申请流程

❌ **不适合的场景**：
- 需要实时数据查询（需要集成数据库）
- 需要复杂计算（需要专门的业务逻辑）
- 需要外部系统调用（需要API集成）

## 6. 实施建议

### 6.1 分阶段实施

1. **第一阶段**：基础话术库
   - 创建常见问题的YAML模板
   - 实现基本的问答流程
   - 测试核心功能

2. **第二阶段**：流程优化
   - 添加复杂分支逻辑
   - 实现状态管理
   - 优化用户体验

3. **第三阶段**：智能化增强
   - 添加问题自动分类
   - 实现解决方案推荐
   - 集成外部系统

### 6.2 最佳实践

1. **话术设计**：
   - 使用清晰的问题选项
   - 提供具体的解决方案
   - 保持友好的语调

2. **流程设计**：
   - 避免过深的嵌套
   - 提供退出机制
   - 记录处理结果

3. **知识库维护**：
   - 定期更新话术
   - 收集用户反馈
   - 优化处理流程

## 总结

`user_interaction` 工具**适合**客服场景，但需要结合其他工具：

- **Memory Toolkit**：存储流程状态和用户信息
- **File Edit Toolkit**：管理话术知识库
- **User Interaction Toolkit**：与用户交互

这种设计既保证了**规范性**（通过YAML模板），又提供了**灵活性**（AI动态调整），是一个很好的平衡方案。
