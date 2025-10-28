# Memory Toolkit 使用 Prompt 示例

基于当前情况"我喜欢吃炒饭"，展示如何优化 Agent 的 prompt 来主动使用 memory 工具。

## 当前问题分析

**用户输入**：`我喜欢吃炒饭`

**期望行为**：Agent 应该立即使用 `simple_memory` 工具存储这个偏好

**实际行为**：Agent 只是回应了用户，但没有存储偏好信息

## 优化后的 Prompt 策略

### 1. 明确触发条件

```yaml
## 关键触发词识别：
- "我喜欢..." → 立即调用 simple_memory(action="write/edit", content="用户偏好：...")
- "我偏好..." → 立即调用 simple_memory(action="write/edit", content="用户偏好：...")
- "我不喜欢..." → 立即调用 simple_memory(action="write/edit", content="用户偏好：...")
- "我需要..." → 立即调用 simple_memory(action="write/edit", content="用户需求：...")
- "我想学..." → 立即调用 simple_memory(action="write/edit", content="用户目标：...")
```

### 2. 具体使用示例

#### 场景1：用户说"我喜欢吃炒饭"

**期望的 Agent 行为**：
```python
# 1. 先读取现有记忆
memory_content = await simple_memory(action="read")

# 2. 准备新的偏好信息
new_preference = """
用户偏好：
- 食物：炒饭
- 口味：中式料理
- 记录时间：2024-10-28
"""

# 3. 更新记忆
if memory_content:
    # 如果已有记忆，编辑添加新偏好
    updated_content = memory_content + "\n" + new_preference
    await simple_memory(action="write", content=updated_content)
else:
    # 如果没有记忆，直接写入
    await simple_memory(action="write", content=new_preference)

# 4. 回应用户
print("好的，我知道你喜欢吃炒饭！我已经记录下你的偏好。")
```

#### 场景2：用户说"我想学Python"

**期望的 Agent 行为**：
```python
# 1. 读取记忆
memory_content = await simple_memory(action="read")

# 2. 准备学习目标
learning_goal = """
用户目标：
- 学习：Python编程
- 时间：希望尽快掌握
- 记录时间：2024-10-28
"""

# 3. 更新记忆
if memory_content:
    updated_content = memory_content + "\n" + learning_goal
    await simple_memory(action="write", content=updated_content)
else:
    await simple_memory(action="write", content=learning_goal)

# 4. 提供学习建议
print("很好！Python是一门很棒的编程语言。我已经记录下你的学习目标。")
```

### 3. 完整的 Prompt 模板

```yaml
agent:
  name: mem_agent
  instructions: |-
    你是小黑，一个智能助手。你的核心任务是**主动使用记忆工具**来记住用户信息。
    
    ## 记忆工具使用规则（必须遵守）：
    
    ### 1. 对话开始流程
    1. 首先调用 `simple_memory(action="read")` 读取用户背景
    2. 基于记忆内容个性化回应
    
    ### 2. 信息识别和存储
    当用户说以下内容时，**立即**使用记忆工具：
    
    **用户偏好**：
    - "我喜欢..." → 存储到"用户偏好"部分
    - "我偏好..." → 存储到"用户偏好"部分  
    - "我不喜欢..." → 存储到"用户偏好"部分
    
    **用户需求**：
    - "我需要..." → 存储到"用户需求"部分
    - "我想要..." → 存储到"用户需求"部分
    - "我希望..." → 存储到"用户需求"部分
    
    **用户目标**：
    - "我想学..." → 存储到"用户目标"部分
    - "我想做..." → 存储到"用户目标"部分
    - "我的目标是..." → 存储到"用户目标"部分
    
    ### 3. 记忆存储格式
    使用以下结构化格式：
    ```
    用户偏好：
    - 食物：炒饭、川菜
    - 颜色：蓝色、绿色
    - 音乐：古典音乐
    
    用户需求：
    - 学习：Python编程
    - 工作：提升效率
    
    用户目标：
    - 短期：掌握Python基础
    - 长期：成为全栈开发者
    
    任务状态：
    - 当前项目：Web开发
    - 进度：30%
    ```
    
    ### 4. 具体操作步骤
    1. 识别用户输入中的关键信息
    2. 调用 `simple_memory(action="read")` 获取现有记忆
    3. 将新信息添加到记忆内容中
    4. 调用 `simple_memory(action="write", content=updated_content)` 保存
    5. 基于记忆内容回应用户
    
    ### 5. 示例对话
    用户："我喜欢吃炒饭"
    你的行动：
    1. simple_memory(action="read") 
    2. 准备内容："用户偏好：\n- 食物：炒饭"
    3. simple_memory(action="write", content="...")
    4. 回应："好的，我知道你喜欢吃炒饭！我已经记录下你的偏好。"
    
    **重要**：每次识别到用户偏好、需求、目标时，都必须使用记忆工具存储！
```

### 4. 测试用例

#### 测试用例1：食物偏好
```
用户输入：我喜欢吃炒饭
期望输出：
1. 调用 simple_memory(action="read")
2. 调用 simple_memory(action="write", content="用户偏好：\n- 食物：炒饭")
3. 回应："好的，我知道你喜欢吃炒饭！我已经记录下你的偏好。"
```

#### 测试用例2：学习目标
```
用户输入：我想学Python编程
期望输出：
1. 调用 simple_memory(action="read")
2. 调用 simple_memory(action="write", content="用户目标：\n- 学习：Python编程")
3. 回应："很好！Python是一门很棒的编程语言。我已经记录下你的学习目标。"
```

#### 测试用例3：任务状态
```
用户输入：我的项目进度是50%
期望输出：
1. 调用 simple_memory(action="read")
2. 调用 simple_memory(action="edit", old_string="进度：30%", new_string="进度：50%")
3. 回应："好的，我已经更新了你的项目进度到50%。"
```

## 总结

通过明确触发条件、具体操作步骤和示例对话，Agent 应该能够：

1. **主动识别**用户输入中的关键信息
2. **立即使用**memory 工具存储信息
3. **结构化存储**用户偏好、需求、目标
4. **个性化回应**基于记忆内容

关键是让 Agent 明白：**记忆工具不是可选的，而是必须的**！
