import os
import yaml
import re
from typing import Dict, Any, Optional, List

import asyncio
import art

from utu.agents import OrchestratorAgent, SimpleAgent, get_agent
from utu.utils import AgentsUtils, PrintUtils
from utu.utils.script_utils import parse_cli_args




def read_skill_meta(skill_name: str, root_dir: str = ".") -> Optional[Dict[str, Any]]:
    """
    高效读取SKILL.md的YAML frontmatter
    
    Args:
        skill_name: 技能名称
        root_dir: 根目录路径
        
    Returns:
        解析后的元数据字典，失败返回None
    """
    try:
        skill_path = os.path.join(root_dir, skill_name, "SKILL.md")
        with open(skill_path, 'r', encoding='utf-8') as f:
            content = f.read(2000)  # 只读前2KB，足够包含frontmatter
        
        # 使用正则表达式提取YAML frontmatter
        match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
        if match:
            return yaml.safe_load(match.group(1))
        return None
    except Exception:
        return None

def scan_skills(root_dir: str = ".", as_string: bool = True) -> Dict[str, Dict[str, Any]] | str:
    """
    扫描所有技能的元数据
    
    Args:
        root_dir: 根目录路径
        as_string: 是否返回格式化的字符串（用于提示词），默认True
        
    Returns:
        技能元数据字典或格式化的字符串
    """
    skills = {}
    for item in os.listdir(root_dir):
        item_path = os.path.join(root_dir, item)
        if os.path.isdir(item_path) and os.path.exists(os.path.join(item_path, "SKILL.md")):
            meta = read_skill_meta(item, root_dir)
            if meta:
                skills[item] = meta
    
    if as_string:
        return format_skills_for_prompt(skills)
    return skills

def format_skills_for_prompt(skills: Dict[str, Dict[str, Any]], max_desc_length: int = 150) -> str:
    """
    将技能信息格式化为适合提示词的字符串
    
    Args:
        skills: 技能元数据字典
        
    Returns:
        格式化的字符串
    """
    if not skills:
        return "暂无可用技能"
    
    lines = ["Available Skills:"]
    for name, meta in skills.items():
        description = meta.get('description', 'No Desc.')
        # 限制描述长度，避免提示词过长
        if len(description) > max_desc_length:
            description = description[:max_desc_length] + "..."
        
        lines.append(f"- {name}: {description}")
    
    return "\n".join(lines)


USAGE_MSG = f"""{"-" * 100}
Usage: `python cli_chat.py --config_name <config_name>`
Quit: exit, quit, q
{"-" * 100}""".strip()


async def main():


    text = art.text2art("Youtu-agent", font="small")
    PrintUtils.print_info(text, color="blue")
    PrintUtils.print_info(USAGE_MSG, color="yellow")

    config = parse_cli_args()
    agent = get_agent(config=config)

    print("agent",agent)
    # skill configs
    # skills_dir = "ref_codes/skills"
    skills_dir = "configs/skills/medical_skills/"
    # TODO: 如果agent有skills工具，利用该工具动态注入提示词

    def update_skills_instruction(agent: SimpleAgent, skills_dir: str, skills_key: str = "SKILLS: [INSERT HERE]"):
        skills_info = scan_skills(skills_dir, as_string=True)
        agent_instruction = agent.current_agent.instructions
        agent_instruction = agent_instruction.replace(skills_key, skills_info)
        agent.current_agent.instructions = agent_instruction
        print("final agent_instruction: \n", agent_instruction)
        return agent


    if isinstance(agent, SimpleAgent):
        await agent.build()
    
    agent = update_skills_instruction(agent, skills_dir)
    print(agent.current_agent.tools )
    history = None
    while True:
        user_input = await PrintUtils.async_print_input("> ")
        if user_input.strip().lower() in ["exit", "quit", "q"]:
            break
        if not user_input.strip():
            continue

        if isinstance(agent, SimpleAgent):
            await agent.chat_streamed(user_input)
        elif isinstance(agent, OrchestratorAgent):
            history = agent.run_streamed(user_input, history)
            await AgentsUtils.print_stream_events(history.stream_events())
        else:
            PrintUtils.print_error(f"Unsupported agent type: {type(agent)}")
            return
    if isinstance(agent, SimpleAgent):
        await agent.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
    # uv run scripts/cli_chat_skills.py  --config_name agents/examples/test_skills_agent
    # uv run scripts/cli_chat_skills.py  --config_name agents/medical/skills_test_agent
