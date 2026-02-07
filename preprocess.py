import jieba

from day05.redis_client import RedisClient
from logger import logger

def preprocess_text(text):
    logger.info(f"原始文本: {text}")
    try:
        return jieba.lcut(text.lower())
    except Exception as e:
        logger.error(f"文本预处理失败: {e}")
        return None

if __name__ == '__main__':
    redis_client = RedisClient()