import json

from logger import logger

import redis

from config import Config


class RedisClient:
    def __init__(self):
        self.logger = logger
        conf = Config()
        try:
            self.client = redis.StrictRedis(
                host=conf.REDIS_HOST,
                port=conf.REDIS_PORT,
                db=conf.REDIS_DB,
                decode_responses=True,
                password=conf.REDIS_PASSWORD,
            )
            self.logger.info("Redis连接成功")
        except Exception as e:
            self.logger.error(f"Redis连接失败:{e}")
            self.client = None

    def set_data(self,key,value):
        try:
            self.client.set(key,json.dumps(value,ensure_ascii=False))
            self.logger.info(f"设置Redis键值对成功: {key} -> {value}")
        except Exception as e:
            self.logger.error(f"设置Redis键值对失败: {e}")

    def get_data(self,key):
        try:
            return json.loads(self.client.get(key))
        except Exception as e:
            self.logger.error(f"获取Redis键值对失败: {e}")
            return None

    def get_answer(self, query):
        try:
            answer = self.client.get(f'answer:{query}')
            if answer:
                self.logger.info(f"获取到的答案: {answer}")
                return answer
            else:
                return None
        except Exception as e:
                self.logger.error(f"获取Redis键值对失败: {e}")

if __name__ == '__main__':
    redis_client = RedisClient()
    redis_client.set_data("test_key","test_value")
    # print(redis_client.get_data("test_key"))
    print(redis_client.get_answer("test_key"))
