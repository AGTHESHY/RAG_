"""
导包
"""
import os,sys
from datetime import datetime

from langchain_community.document_loaders import TextLoader
from langchain_community.document_loaders.markdown import UnstructuredMarkdownLoader
from langchain.text_splitter import MarkdownTextSplitter

current_dir = os.path.dirname(os.path.abspath(__file__))
rag_qa_path = os.path.dirname(current_dir)
sys.path.insert(0, rag_qa_path)
project_root = os.path.dirname(rag_qa_path)
sys.path.insert(0, project_root)

# 导入自定义包
# 文本解析
from edu_document_loaders import OCRPDFLoader, OCRDOCLoader, OCRPPTLoader, OCRIMGLoader
from edu_text_spliter import AliTextSplitter, ChineseRecursiveTextSplitter
from config import Config
from logger import logger

conf = Config()
document_loaders = {
    ".txt":TextLoader,
    ".pdf":OCRPDFLoader,
    ".docx":OCRDOCLoader,
    ".ppt":OCRPPTLoader,
    ".pptx":OCRPPTLoader,
    '.jpg':OCRIMGLoader,
    '.png':OCRIMGLoader,
    ".md":UnstructuredMarkdownLoader
}

def load_documents_from_directory(directory_path):
    documents = []
    # 获取支持的文件拓展名集合
    supported_extensions = set(document_loaders.keys())
    # 从目录中提取"学科类别",充当元数据(目标:把ai_data->提取AI作为source)
    source = os.path.basename(directory_path).replace("_data","")
    # 遍历目录机器所有的子目录
    for root,_,files in os.walk(directory_path):
        # files:['LLM基础.pdf','人工智能.md']
        for file in files:
            # 构建文件的完整路径
            file_path = os.path.join(root,file)
            # 提前文件的拓展名,转为小写
            file_extension = os.path.splitext(file)[1].lower()
            # 若文件类型在支持列表中,执行加载逻辑
            if file_extension in supported_extensions:
                try:
                    # 根据文件拓展名获取对应的文件加载器
                    loader_class = document_loaders[file_extension]
                    # 调用加载器load方法加载文档内容
                    if file_extension == '.txt':
                        loader = loader_class(file_path, encoding="utf-8")
                    else:
                        loader = loader_class(file_path)

                        loaded_docs = loader.load()
                        # 为每个文档添加元数据(方便后续rag系统检索时溯源)
                        for doc in loaded_docs:
                            doc.metadata["source"] = source
                            doc.metadata["file_path"] = file_path
                            doc.metadata['timestamp'] = datetime.now().isoformat()
                            documents.append(doc)

                            # 记录info级别日志
                            logger.info(f"成功加载文档: {file_path}, 元数据: {doc.metadata}")

                except Exception as e:
                        logger.error(f"加载文档 {file_path} 时出错: {e}")

# todo 定义函数,处理文档并进行分层切分,返回子块结果
def process_documents(directory_path,
                      parent_chunk_size=conf.PARENT_CHUNK_SIZE,
                      child_chunk_size=conf.CHILD_CHUNK_SIZE,
                      chunk_overlap=conf.CHUNK_OVERLAP,):
    """
    加载文档并且进行分层切块,先切成大粒度父块,在将父块切成小粒度子块,子块关联父块
    :param directory_path:文档目录路径
    :param parent_chunk_size: 父块切分长度(大粒度)
    :param child_chunk_size:  子块切分长度(小粒度)
    :param chunk_overlap:     子块切分重叠长度(确保上下文关联)
    :return:                  带元数据的子块列表(每个子块包含父块关联信息)
    """
    # 调用加载函数,从目录中加载所有文档
    documents = load_documents_from_directory(directory_path)
    logger.info(f"加载的文档数量: {len(documents)}")
    # 初始化切分器:区分通用文档和markdown文档
    # 通用文登切分
    # 初始化父块和子块分词器(通用),适合txt/pdf/word等 基于中文语义进行分割
    parent_splitter = ChineseRecursiveTextSplitter(chunk_size=parent_chunk_size, chunk_overlap=chunk_overlap)
    child_splitter = ChineseRecursiveTextSplitter(chunk_size=child_chunk_size, chunk_overlap=chunk_overlap)
    # 初始化markdown专用分词器,基于markdown语法结构分割,例如:按照标题,段落
    markdown_parent_splitter = MarkdownTextSplitter(chunk_size=parent_chunk_size, chunk_overlap=chunk_overlap)
    markdown_child_splitter = MarkdownTextSplitter(chunk_size=child_chunk_size, chunk_overlap=chunk_overlap)
    # 初始化子块列表,存储最终切分结果
    child_chunks = []
    # 遍历每个原始文档(带索引i,用于生成唯一id)
    for i, doc in enumerate(documents):
        # 获取文档的拓展名,判断是否为markdown文件
        file_extension = os.path.splitext(doc.metadata.get("file_path",""))[1].lower()
        is_markdown = (file_extension == '.md')
        # 更具文件类型选择切分器
        parent_splitter_to_use = markdown_parent_splitter if is_markdown else parent_splitter
        logger.info(f"正在处理文档: {doc.metadata.get('file_path','未知路径')}, 是否为markdown: {is_markdown}")
        child_splitter_to_use = markdown_child_splitter if is_markdown else child_splitter
        logger.info(f"使用的父块切分器: {'Markdown' if is_markdown else '通用'}")
        # 将文档切分成大块
        parent_docs = parent_splitter_to_use.split_documents([doc])
        # 遍历每个父块(带索引j,用于生成唯一id)
        for j,parent_doc in enumerate(parent_docs):
            # 生成父块唯一ID
            parent_id = f'doc_{i}_parent_{j}'
            # 为父块添加元数据 parent_id,parent_content
            parent_doc.metadata['parent_id'] = parent_id
            parent_doc.metadata['parent_content'] = parent_doc.page_content
            # 将父块切分成小块 小粒度,便于精准匹配
            sub_chunks = child_splitter_to_use.split_documents([parent_doc])
            # 遍历每个子块(带索引k,用于生成唯一id)
            for k,sub_chunk in enumerate(sub_chunks):
                # 为子块添加元数据 parent_id,patent_content
                sub_chunk.metadata['parent_id'] = parent_id
                sub_chunk.metadata['parent_content'] = parent_doc.page_content
                # 生成子块唯一的id
                sub_chunk.metadata["id"] = f"{parent_id}_child_{k}"
                # 将子块添加到子块列表中
                child_chunks.append(sub_chunk)
    # 记录切分后的子总块数
    logger.info(f'子块数量:{len(child_chunks)}')
    return child_chunks


