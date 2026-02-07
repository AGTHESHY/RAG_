import time

from day05.bm25_search import BM25Search
from day05.mysql_client import MySQLClient
from logger import logger
from day05.redis_client import RedisClient


class MySQLASystem:
    # 类初始化方法
    def __init__(self):
        self.logger = logger
        self.mysql_client = MySQLClient()
        self.redis_client = RedisClient()
        self.bm25_search = BM25Search(self.redis_client, self.mysql_client)

    # 处理用户查询的核心方法:调用bm25搜索，记录日志与耗时，并且返回结果
    def query(self, query):
        start_time = time.time()
        self.logger.info("Start query")
        answer, _ = self.bm25_search.sear