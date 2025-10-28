"""
Skills Toolkit - 技能管理工具包

@author: jiaohuix
@date: 2025/10/28 20:03
@description: 读取和管理Skills的工具包，支持读取指定技能内容和特定章节
"""

import os
import re
import yaml
from typing import Dict, Any, Optional, List

from utu.tools.base import AsyncBaseToolkit, register_tool
from utu.config import ToolkitConfig
from utu.utils import get_logger

logger = get_logger(__name__)


class SkillsManagerToolkit(AsyncBaseToolkit):
    """技能管理工具包
    
    提供技能扫描、读取和管理功能，支持按章节读取技能内容。
    """

    def __init__(self, config: ToolkitConfig = None):
        super().__init__(config)
        self.skills_dir = self.config.config.get("skills_dir", "ref_codes/skills")
        logger.info(f"Skills directory: {self.skills_dir}")

    def _read_skill_meta(self, skill_name: str) -> Optional[Dict[str, Any]]:
        """读取技能的YAML frontmatter元数据
        
        Args:
            skill_name: 技能名称
            
        Returns:
            解析后的元数据字典，失败返回None
        """
        try:
            skill_path = os.path.join(self.skills_dir, skill_name, "SKILL.md")
            if not os.path.exists(skill_path):
                logger.warning(f"Skill file not found: {skill_path}")
                return None
                
            with open(skill_path, 'r', encoding='utf-8') as f:
                content = f.read(2000)  # 只读前2KB，足够包含frontmatter
            
            # 使用正则表达式提取YAML frontmatter
            match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
            if match:
                return yaml.safe_load(match.group(1))
            return None
        except Exception as e:
            logger.error(f"Failed to read skill meta for {skill_name}: {e}")
            return None

    def _scan_skills(self) -> Dict[str, Dict[str, Any]]:
        """扫描所有技能的元数据
        
        Returns:
            技能元数据字典
        """
        skills = {}
        
        try:
            if not os.path.exists(self.skills_dir):
                logger.warning(f"Skills directory not found: {self.skills_dir}")
                return skills
                
            for item in os.listdir(self.skills_dir):
                item_path = os.path.join(self.skills_dir, item)
                if os.path.isdir(item_path) and os.path.exists(os.path.join(item_path, "SKILL.md")):
                    meta = self._read_skill_meta(item)
                    if meta:
                        skills[item] = meta
        except Exception as e:
            logger.error(f"Failed to scan skills: {e}")
            
        return skills

    def _format_skills_for_prompt(self, skills: Dict[str, Dict[str, Any]], max_desc_length: int = 1000) -> str:
        """将技能信息格式化为适合提示词的字符串
        
        Args:
            skills: 技能元数据字典
            max_desc_length: 描述最大长度
            
        Returns:
            格式化的字符串
        """
        if not skills:
            return "暂无可用技能"
        
        lines = ["Available Skills:"]
        for name, meta in skills.items():
            description = meta.get('description', 'No Description')
            if len(description) > max_desc_length:
                description = description[:max_desc_length] + "..."
            lines.append(f"- {name}: {description}")
        
        return "\n".join(lines)

    def _read_skill_content(self, skill_name: str) -> Optional[str]:
        """读取技能的完整内容
        
        Args:
            skill_name: 技能名称
            
        Returns:
            技能内容字符串，失败返回None
        """
        try:
            skill_path = os.path.join(self.skills_dir, skill_name, "SKILL.md")
            if not os.path.exists(skill_path):
                logger.warning(f"Skill file not found: {skill_path}")
                return None
                
            with open(skill_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Failed to read skill content for {skill_name}: {e}")
            return None

    def _extract_sections(self, content: str, sections: List[str]) -> str:
        """从技能内容中提取指定章节
        
        Args:
            content: 技能内容
            sections: 要提取的章节标题列表
            
        Returns:
            提取的章节内容
        """
        if not content or not sections:
            return content
            
        extracted_sections = []
        
        # 将内容按行分割
        lines = content.split('\n')
        current_section = None
        current_content = []
        
        for line in lines:
            # 检查是否是章节标题
            if line.startswith('#'):
                # 保存之前的章节
                if current_section and current_content:
                    extracted_sections.append('\n'.join(current_content))
                
                # 检查是否是目标章节
                current_section = line.strip()
                current_content = [line]
                
                # 检查是否匹配目标章节
                is_target_section = False
                for target_section in sections:
                    if target_section in current_section:
                        is_target_section = True
                        break
                
                if not is_target_section:
                    current_section = None
                    current_content = []
            else:
                if current_section:
                    current_content.append(line)
        
        # 保存最后一个章节
        if current_section and current_content:
            extracted_sections.append('\n'.join(current_content))
        
        return '\n\n'.join(extracted_sections) if extracted_sections else content

    # @register_tool
    # async def scan_skills(self) -> str:
    #     """扫描并返回所有可用技能的概览信息
        
    #     Returns:
    #         格式化的技能列表字符串，适合用于提示词
    #     """
    #     logger.info("Scanning available skills")
    #     skills = self._scan_skills()
    #     result = self._format_skills_for_prompt(skills)
    #     logger.info(f"Found {len(skills)} skills")
    #     return result

    @register_tool
    async def read_skill(self, skill_name: str, sections: List[str] = []) -> str:
        """读取指定技能的内容
        
        Args:
            skill_name: 技能名称
            sections: 要读取的章节列表， 默认不传读取全部；如果需要读取某几节，使用： ["## 概述", "## 使用场景"]。
                     如果为None，则读取完整内容
        
        Returns:
            技能内容字符串
        """
        logger.info(f"Reading skill: {skill_name}, sections: {sections}")
        
        # 首先检查技能是否存在
        skills = self._scan_skills()
        if skill_name not in skills:
            available_skills = list(skills.keys())
            error_msg = f"Skill '{skill_name}' not found. Available skills: {available_skills}"
            logger.warning(error_msg)
            return error_msg
        
        # 读取技能内容
        content = self._read_skill_content(skill_name)
        if not content:
            error_msg = f"Failed to read content for skill '{skill_name}'"
            logger.error(error_msg)
            return error_msg
        
        # 如果指定了章节，则提取相应章节
        if sections:
            content = self._extract_sections(content, sections)
            logger.info(f"Extracted sections: {sections}")
        
        logger.info(f"Successfully read skill: {skill_name}")
        return content

    # @register_tool
    # async def get_skill_meta(self, skill_name: str) -> str:
    #     """获取指定技能的元数据信息
        
    #     Args:
    #         skill_name: 技能名称
        
    #     Returns:
    #         技能的元数据信息（JSON格式字符串）
    #     """
    #     logger.info(f"Getting meta for skill: {skill_name}")
        
    #     meta = self._read_skill_meta(skill_name)
    #     if not meta:
    #         error_msg = f"Failed to get meta for skill '{skill_name}'"
    #         logger.warning(error_msg)
    #         return error_msg
        
    #     logger.info(f"Successfully got meta for skill: {skill_name}")
    #     return f"Skill: {skill_name}\nMeta: {meta}"

    # @register_tool
    # async def list_skills(self) -> str:
    #     """列出所有可用技能的详细信息
        
    #     Returns:
    #         所有技能的详细信息列表
    #     """
    #     logger.info("Listing all skills")
    #     skills = self._scan_skills()
        
    #     if not skills:
    #         return "No skills found"
        
    #     result_lines = [f"Found {len(skills)} skills:"]
    #     for name, meta in skills.items():
    #         result_lines.append(f"\n--- {name} ---")
    #         result_lines.append(f"Description: {meta.get('description', 'No description')}")
    #         result_lines.append(f"License: {meta.get('license', 'Not specified')}")
    #         result_lines.append(f"Category: {meta.get('metadata', {}).get('category', 'Not specified')}")
        
    #     result = '\n'.join(result_lines)
    #     logger.info(f"Listed {len(skills)} skills")
    #     return result
