# 导包
from rank_bm25 import BM25Okapi
import numpy as np
import sys, os
from logger import logger
from preprocess import preprocess_text
class BM25Search:
    def __init__(self, redis_client, mysql_client):
        self.logger = logger
        self.redis_client = redis_client
        self.mysql_client = mysql_client
        self.bm25 = None
        self.questions = None
        self.original_questions = None
        self._load_data()

    def _load_data(self):
        # 定义redis缓存键(用于区分原始问题和分词后的问题的缓存)
        original_key = 'qa_original_questions'
        tokenized_key = 'qa_tokenized_questions'

        # 从redis中获取原始问题(缓存读取速度快,减少数据库访问)
        self.original_questions = self.redis_client.get_data(original_key)
        tokenized_questions = self.redis_client.get_data(tokenized_key)

        # 如果redis缓存中无数据(或者数据不完整),则从mysql加载更新缓存(redis)
        if not self.original_questions or not tokenized_questions:
            # 从mysql数据库中获取原始问题的
            self.original_questions = self.mysql_client.fetch_questions()
            # 若mysql中无问题数据，记录告警日志并返回
            if not self.original_questions:
                self.logger.error("从MySQL加载问题数据失败, 请检查数据库连接和表结构")
                return
            tokenized_questions = [preprocess_text(question[0]) for question in self.original_questions]
            # 将原始问题->字符串列表，缓存到redis
            self.redis_client.set_data(original_key, [question[0] for question in self.original_questions])
            self.redis_client.set_data(tokenized_key, tokenized_questions) # 将分词后的问题->字符串列表，缓存到redis
        # 保存分词后的问题列表，后期bm25计算得时候使用
        self.questions = tokenized_questions

        # 初始化BM25模型
        self.bm25 = BM25Okapi(tokenized_questions)
        self.logger.info(f"BM25模型初始化完成, 问题数量: {len(self.questions)}")

    def _softmax(self, scores):
        # 计算指数分数
        exp_scores = np.exp(scores - np.max(scores))
        # 归一化指数分数，得到概率分布
        return exp_scores / np.sum(exp_scores, axis=0)

    def search(self, query, threshold=0.85):
        # 检查查询有效性
        if not query or not isinstance(query, str):
            self.logger.error("查询参数无效, 请输入非空字符串")
            return None, False
        cached_answer = self.redis_client.get_data(query)
        return None