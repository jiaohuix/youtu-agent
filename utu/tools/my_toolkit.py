import math
import json
from datetime import datetime

import requests

from utu.tools.base import AsyncBaseToolkit, register_tool
from utu.config import ToolkitConfig
from utu.utils import get_logger

logger = get_logger(__name__)

class MyToolkit(AsyncBaseToolkit):
    ''' 自定义工具包：支持时间/天气/数学计算 '''

    def __init__(self, config: ToolkitConfig = None):
        super().__init__(config)

    @register_tool
    async def get_current_time(self) -> str:
        """
        获取当前的日期和时间，包括星期几。
        
        Returns:
            str: 当前时间的详细信息，格式为 "YYYY年MM月DD日 HH:MM:SS 星期X"
        """
        current_time = datetime.now()
        formatted_time = current_time.strftime("%Y年%m月%d日 %H:%M:%S")
        weekday_english = current_time.strftime("%A")
        weekday_chinese = {
            "Monday": "星期一",
            "Tuesday": "星期二",
            "Wednesday": "星期三",
            "Thursday": "星期四",
            "Friday": "星期五",
            "Saturday": "星期六",
            "Sunday": "星期日"
        }.get(weekday_english, "未知")
        return f"{formatted_time} {weekday_chinese}"

    @register_tool
    async def get_weather(self, city: str) -> str:
        """
        使用wttr.in服务获取指定城市的天气预报信息。

        参数:
            city: 城市名称，例如："北京"、"纽约"、"东京"、"武汉"
            如果为None，将返回当前城市的天气。
        返回:
            str: Markdown格式的天气预报信息。
        """
        try:
            # endpoint = "https://wttr.in/{}?format=j1"
            endpoint = "https://wttr.in/{}"
            if city:
                response = requests.get(endpoint.format(city))
            else:
                response = requests.get(endpoint.format(""))
            response.raise_for_status()
            text_result = response.text
            logger.info(f"Weather data for {city}: {text_result[:100]}...")  # 只记录前100字符
            return text_result
        except Exception as e:
            logger.error(f"Error in getting weather for {city}: {str(e)}")
            return json.dumps({"operation": "get_current_weather", "error": str(e)})


    @register_tool
    async def calculation(self, expression: str) -> str:
        """
        执行数学计算，支持加减乘除、幂运算及基础函数（sin/cos/sqrt等）
        
        Args:
            expression: 数学表达式字符串，例如"2+3*4"、"sqrt(16)"、"sin(pi/2)"
        
        Returns:
            计算结果或错误信息
        """
        try:
            # 安全执行数学计算，限制可用函数
            allowed = {
                'math': math,
                'pi': math.pi,
                'e': math.e
            }
            result = eval(expression, {"__builtins__": None}, allowed)
            return f"计算结果: {result}"
        except Exception as e:
            return f"计算错误: {str(e)}. 请检查表达式格式"