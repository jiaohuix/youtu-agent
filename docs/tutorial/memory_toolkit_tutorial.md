# Memory Toolkit 使用教程

基于 HelloAgents 框架设计理念，为 youtu-agent 的 `memory_simple` 工具编写使用指南。

## 目录

- [1. Memory Toolkit 概述](#1-memory-toolkit-概述)
- [2. 核心功能解析](#2-核心功能解析)
- [3. 使用场景和最佳实践](#3-使用场景和最佳实践)
- [4. 实际使用示例](#4-实际使用示例)
- [5. 高级技巧](#5-高级技巧)

## 1. Memory Toolkit 概述

### 1.1 设计理念

`memory_simple` 工具基于**分层记忆架构**设计，参考 HelloAgents 框架的记忆系统：

- **简单存储**：使用字符串作为存储介质
- **跨会话持久化**：信息在会话间保持连续性
- **安全机制**：提供覆盖和编辑警告
- **结构化支持**：支持 JSON/YAML 格式存储

### 1.2 核心操作

```python
# 三种基本操作
simple_memory(action="read")     # 读取记忆
simple_memory(action="write", content="...")  # 写入记忆
simple_memory(action="edit", old_string="...", new_string="...")  # 编辑记忆
```

## 2. 核心功能解析

### 2.1 读取记忆 (Read)

**用途**：获取当前存储的所有记忆内容

```python
# 基本用法
result = await simple_memory(action="read")
print(result)  # 返回完整的记忆内容
```

**使用时机**：
- 对话开始时了解用户背景
- 检查任务进度和状态
- 回顾历史信息

### 2.2 写入记忆 (Write)

**用途**：替换整个记忆内容

```python
# 基本用法
content = """
用户信息：
- 姓名：张三
- 偏好：Python开发
- 当前项目：Web应用

任务状态：
- 进度：30%
- 下一步：数据库设计
"""

result = await simple_memory(action="write", content=content)
```

**安全机制**：
- 覆盖现有内容时会发出警告
- 显示被覆盖的原始内容
- 确认操作成功

### 2.3 编辑记忆 (Edit)

**用途**：精确修改记忆中的特定内容

```python
# 基本用法
result = await simple_memory(
    action="edit",
    old_string="进度：30%",
    new_string="进度：50%"
)
```

**安全机制**：
- 检查目标字符串是否存在
- 多匹配时发出警告
- 精确替换避免误操作

## 3. 使用场景和最佳实践

### 3.1 用户上下文管理

```python
# 场景：新用户首次对话
user_context = {
    "user_id": "user_123",
    "name": "李四",
    "preferences": {
        "language": "Python",
        "framework": "FastAPI",
        "database": "PostgreSQL"
    },
    "experience_level": "intermediate",
    "current_goals": ["学习微服务", "提升性能优化"]
}

# 存储为结构化格式
content = f"""
用户档案：
{json.dumps(user_context, ensure_ascii=False, indent=2)}

对话历史：
- 首次对话：{datetime.now().strftime('%Y-%m-%d %H:%M')}
- 关注点：微服务架构设计
"""

await simple_memory(action="write", content=content)
```

### 3.2 任务进度跟踪

```python
# 场景：项目开发任务
task_progress = """
项目：电商系统开发

阶段1：需求分析 ✅
- 用户需求收集完成
- 功能规格书已制定

阶段2：系统设计 🔄
- 数据库设计：80%
- API设计：60%
- 前端架构：40%

阶段3：开发实现 ⏳
- 后端API：0%
- 前端界面：0%
- 数据库实现：0%

下一步行动：
1. 完成数据库表结构设计
2. 确定API接口规范
3. 搭建开发环境

重要提醒：
- 需要集成支付系统
- 考虑高并发处理
- 安全认证机制设计
"""

await simple_memory(action="write", content=task_progress)
```

### 3.3 学习进度记录

```python
# 场景：学习辅导
learning_record = """
学习计划：Python进阶

已完成：
- 基础语法复习 ✅
- 面向对象编程 ✅
- 异常处理机制 ✅
- 文件操作 ✅

进行中：
- 异步编程 (进度：60%)
  - async/await 语法掌握
  - 协程概念理解
  - 待学习：asyncio库深入

待学习：
- 设计模式
- 性能优化
- 测试驱动开发

学习资源：
- 推荐书籍：《Python高级编程》
- 在线课程：Coursera Python专项
- 实践项目：个人博客系统

学习目标：
- 3个月内完成进阶课程
- 完成2个实战项目
- 准备技术面试
"""

await simple_memory(action="write", content=learning_record)
```

## 4. 实际使用示例

### 4.1 完整对话流程

```python
# 步骤1：对话开始 - 读取记忆
memory_content = await simple_memory(action="read")
if memory_content:
    print("从记忆中了解到：")
    print(memory_content)
else:
    print("这是我们的第一次对话！")

# 步骤2：收集新信息
user_input = "我想学习机器学习，有Python基础"
new_info = f"""
学习需求更新：
- 目标：机器学习
- 基础：Python已掌握
- 时间：希望3个月内入门
- 偏好：实践项目为主
"""

# 步骤3：更新记忆
if memory_content:
    # 编辑现有记忆
    updated_content = memory_content + "\n\n" + new_info
    await simple_memory(action="write", content=updated_content)
else:
    # 写入新记忆
    await simple_memory(action="write", content=new_info)

# 步骤4：提供建议
print("基于你的情况，我建议：")
print("1. 先学习NumPy和Pandas")
print("2. 然后学习Scikit-learn")
print("3. 最后尝试TensorFlow或PyTorch")

# 步骤5：更新学习计划
learning_plan = """
机器学习学习路径：

阶段1：数据科学基础 (2周)
- NumPy数组操作
- Pandas数据处理
- Matplotlib可视化

阶段2：机器学习算法 (4周)
- 监督学习：回归、分类
- 无监督学习：聚类、降维
- 模型评估和调优

阶段3：深度学习入门 (6周)
- 神经网络基础
- TensorFlow/PyTorch
- 实战项目

推荐资源：
- 《Python机器学习》
- Kaggle竞赛
- GitHub开源项目
"""

await simple_memory(action="edit", 
                   old_string="学习需求更新：",
                   new_string=learning_plan)
```

### 4.2 错误处理示例

```python
# 场景：编辑不存在的内容
try:
    result = await simple_memory(
        action="edit",
        old_string="不存在的文本",
        new_string="新文本"
    )
    print(result)  # "Error: '不存在的文本' not found in memory."
except Exception as e:
    print(f"编辑失败：{e}")

# 场景：多匹配警告
content = """
任务1：完成报告
任务2：完成报告
任务3：完成报告
"""
await simple_memory(action="write", content=content)

# 尝试编辑
result = await simple_memory(
    action="edit",
    old_string="完成报告",
    new_string="已完成报告"
)
print(result)  # "Warning: Found 3 occurrences of '完成报告'..."
```

## 5. 高级技巧

### 5.1 结构化数据存储

```python
# 使用JSON格式存储复杂数据
import json

user_data = {
    "profile": {
        "name": "王五",
        "age": 28,
        "occupation": "软件工程师"
    },
    "projects": [
        {
            "name": "电商系统",
            "status": "进行中",
            "progress": 75
        },
        {
            "name": "移动应用",
            "status": "规划中",
            "progress": 0
        }
    ],
    "skills": {
        "languages": ["Python", "JavaScript", "Java"],
        "frameworks": ["Django", "React", "Spring"],
        "databases": ["PostgreSQL", "MongoDB", "Redis"]
    },
    "preferences": {
        "communication_style": "详细说明",
        "learning_pace": "中等",
        "focus_areas": ["后端开发", "系统设计"]
    }
}

# 存储为JSON字符串
content = f"""
用户数据：
{json.dumps(user_data, ensure_ascii=False, indent=2)}

最后更新：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

await simple_memory(action="write", content=content)
```

### 5.2 记忆版本管理

```python
# 场景：保存记忆版本历史
def save_memory_version(content, version_note):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    versioned_content = f"""
=== 记忆版本 {timestamp} ===
版本说明：{version_note}

{content}

=== 历史版本 ===
- v1: 初始用户信息
- v2: 添加项目信息
- v3: 更新技能列表
"""
    return versioned_content

# 使用示例
new_content = save_memory_version(user_data, "添加新项目信息")
await simple_memory(action="write", content=new_content)
```

### 5.3 记忆搜索和过滤

```python
# 场景：在记忆内容中搜索特定信息
async def search_in_memory(keyword):
    content = await simple_memory(action="read")
    if not content:
        return "没有找到记忆内容"
    
    lines = content.split('\n')
    matching_lines = [line for line in lines if keyword.lower() in line.lower()]
    
    if matching_lines:
        return f"找到包含 '{keyword}' 的内容：\n" + '\n'.join(matching_lines)
    else:
        return f"没有找到包含 '{keyword}' 的内容"

# 使用示例
result = await search_in_memory("Python")
print(result)
```

### 5.4 记忆备份和恢复

```python
# 场景：记忆备份
async def backup_memory():
    content = await simple_memory(action="read")
    if content:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = f"memory_backup_{timestamp}.txt"
        
        with open(backup_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return f"记忆已备份到：{backup_file}"
    else:
        return "没有记忆内容需要备份"

# 场景：记忆恢复
async def restore_memory(backup_file):
    try:
        with open(backup_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        result = await simple_memory(action="write", content=content)
        return f"记忆已从 {backup_file} 恢复"
    except FileNotFoundError:
        return f"备份文件 {backup_file} 不存在"
```

## 6. 最佳实践总结

### 6.1 记忆组织原则

1. **结构化存储**：使用 JSON/YAML 格式存储复杂数据
2. **版本控制**：重要更新时记录版本信息
3. **分类管理**：按用户、项目、学习等分类组织
4. **定期清理**：删除过时或重复的信息

### 6.2 安全使用建议

1. **备份重要信息**：定期备份记忆内容
2. **谨慎编辑**：编辑前确认目标内容
3. **验证操作**：重要操作后验证结果
4. **错误处理**：妥善处理操作失败情况

### 6.3 性能优化

1. **合理分段**：避免单次写入过多内容
2. **及时更新**：信息变化时及时更新记忆
3. **有效检索**：使用关键词快速定位信息
4. **定期维护**：清理无用信息保持记忆整洁

## 总结

`memory_simple` 工具虽然简单，但通过合理的使用策略和最佳实践，可以实现强大的跨会话记忆功能。结合 HelloAgents 框架的设计理念，我们可以构建出高效、安全、易用的记忆管理系统。

记住：**好的记忆管理是智能助手持续学习的基础**！
