import configparser
import os

# todo 1 配置文件
# 获取当前文件的绝对路径
current_file_path = os.path.abspath(__file__)
# 获取当前文件所在目录的绝对路径
current_dir = os.path.dirname(current_file_path)
# 获取项目路径的绝对路径
project_root = os.path.dirname(current_dir)
# 拼接配置文件的完整路径
config_file_path = os.path.join(project_root, "config.ini")

# todo 2 解析配置文件
class Config:
    def __init__(self,config_file_path=config_file_path):
        self.config = configparser.ConfigParser()
        self.config.read(config_file_path)
        self.MYSQL_HOST = self.config.get("mysql","host", fallback="localhost")
        self.MYSQL_PASSWORD = self.config.get("mysql","password",fallback="root")
        self.MYSQL_USER = self.config.get("mysql","user",fallback="root")
        self.MYSQL_DATABASE = self.config.get("mysql","database",fallback="subjects_kg")
        self.MYSQL_PORT = self.config.getint("mysql","port",fallback=3306)


        self.REDIS_HOST = self.config.get("redis", "host", fallback="localhost")
        self.REDIS_PORT = self.config.getint("redis", "port", fallback=6379)
        self.REDIS_PASSWORD = self.config.get("redis", "password", fallback="1234")
        self.REDIS_DB = self.config.getint("redis", "db", fallback=0)

        # 3.3解析日志配置文件
        self.LOG_FILE = self.config.get('logger', 'log_file', fallback='logs/app.log')

        # 3.4milvus配置
        self.MILVUS_HOST = self.config.get('milvus', 'host', fallback='localhost')
        self.MILVUS_PORT = self.config.get('milvus', 'port', fallback='19530')
        self.MILVUS_DATABASE_NAME = self.config.get('milvus', 'database_name', fallback='itcast')
        self.MILVUS_COLLECTION_NAME = self.config.get('milvus', 'collection_name', fallback='edurag_final')

        # LLM 配置
        # LLM 模型名
        self.LLM_MODEL = self.config.get('llm', 'model', fallback='qwen-plus')
        # DashScope API 密钥
        self.DASHSCOPE_API_KEY = self.config.get('llm', 'dashscope_api_key')
        # DashScope API 地址
        self.DASHSCOPE_BASE_URL = self.config.get('llm', 'dashscope_base_url',
                                                  fallback='https://dashscope.aliyuncs.com/compatible-mode/v1')

        # 检索参数
        # 父块大小
        self.PARENT_CHUNK_SIZE = self.config.getint('retrieval', 'parent_chunk_size', fallback=1200)
        # 子块大小
        self.CHILD_CHUNK_SIZE = self.config.getint('retrieval', 'child_chunk_size', fallback=300)
        # 块重叠大小
        self.CHUNK_OVERLAP = self.config.getint('retrieval', 'chunk_overlap', fallback=50)
        # 检索返回数量
        self.RETRIEVAL_K = self.config.getint('retrieval', 'retrieval_k', fallback=5)
        # 最终候选数量
        self.CANDIDATE_M = self.config.getint('retrieval', 'candidate_m', fallback=2)

        # 应用配置
        # 有效来源列表
        self.VALID_SOURCES = eval(
            self.config.get('app', 'valid_sources', fallback='["ai", "java", "test", "ops", "bigdata"]'))
        # 客服电话
        self.CUSTOMER_SERVICE_PHONE = self.config.get('app', 'customer_service_phone', fallback='12345678')


if __name__ == '__main__':
    config = Config(config_file_path)
    print(config.MYSQL_HOST)
    print(config.MYSQL_PASSWORD)
    print(config.MYSQL_USER)
    print(config.MYSQL_DATABASE)
