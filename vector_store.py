# 导入 BGE-M3 嵌入函数，用于生成文档和查询的向量表示
from milvus_model.hybrid import BGEM3EmbeddingFunction
# 导入 Milvus 相关类，用于操作向量数据库
from pymilvus import MilvusClient, DataType, AnnSearchRequest, WeightedRanker
# 导入 Document 类，用于创建文档对象
from langchain.docstore.document import Document
# 导入 CrossEncoder，用于重排序和 NLI 判断
from sentence_transformers import CrossEncoder
# 导入 hashlib 模块，用于生成唯一 ID 的哈希值
import hashlib
import os, sys, torch

current_dir = os.path.dirname(os.path.abspath(__file__))
# 获取core文件所在的目录的绝对路径
rag_qa_path = os.path.dirname(current_dir)
# 获取项目根目录的绝对路径
project_root = os.path.dirname(rag_qa_path)
# 将项目根目录添加到系统路径中，以便导入项目中的其他模块
sys.path.append(project_root)

from config import Config
from logger import logger

conf = Config()

# todo 定义VectorStore类,封装向量库的核心功能(集合管理,文档入库)
class VectorStore:
    # 初始化类方法:配置