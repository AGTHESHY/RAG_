"""
实现双端输出    控制台_文件端
"""

import logging
import os

# todo 1.计算日志文件最终保存路径
module_path = os.path.abspath(__file__)
base_path = os.path.dirname(module_path)
current_path = os.path.dirname(base_path)
# 拼接完整日志
log_file = os.path.join(current_path, 'logs/app.log')


# todo2 封装日志配置函数(实现可复用的双端输出日志)
def setup_logger(log_file=log_file):
    """
    创建并返回1个日志记录器 ,支持日志同时输出到控制台和文件,避免重复添加处理器
    :param log_file: 日志文件路径
    :return:  日志处理器
    """

    # 1.确保日志目录存在
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    # 2.创建日志记录器(核心: 管理日志记录器和日志级别)
    logger = logging.getLogger("EduRAG")
    logger.setLevel(logging.INFO)

    # 3.避免重复添加日志记录器,做一个判断
    if not logger.handlers:
        # 3.1创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)

        # 3.2创建文件处理器(用日志输出到本地文件中)
        file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
        file_handler.setLevel(logging.INFO)

        # 3.3定义日志输出格式
        formatter = logging.Formatter("%(asctime)s-%(name)s-%(levelname)s-%(message)s")

        # 3.4为两个处理器分别绑定日志格式
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)

        # 3.5把处理添加到日志记录器中
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    return logger

#todo 3 初始化日志记录器
logger=setup_logger()
print(logger)
