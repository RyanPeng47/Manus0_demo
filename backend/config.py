"""
配置文件加载模块
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)


class Config:
    """应用配置"""

    # DeepSeek API 配置
    DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', '')
    DEEPSEEK_MODEL = os.getenv('DEEPSEEK_MODEL', 'deepseek-reasoner')
    DEEPSEEK_MAX_TOKENS = int(os.getenv('DEEPSEEK_MAX_TOKENS', '4096'))
    DEEPSEEK_BASE_URL = "https://api.deepseek.com"

    @classmethod
    def validate(cls):
        """验证必需的配置项"""
        if not cls.DEEPSEEK_API_KEY:
            raise ValueError(
                "⚠️  未配置 DEEPSEEK_API_KEY!\n"
                "请在 backend/.env 文件中设置你的 DeepSeek API Key\n"
                "获取地址: https://platform.deepseek.com/api_keys"
            )
        return True


# 验证配置
Config.validate()
