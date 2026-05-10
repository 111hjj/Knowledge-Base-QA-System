from .vector_store_manager import VectorStoreManager
from .llm_manager import LLMManager


class RAGCore:
    """
    RAG核心协调器
    职责：
    1. 协调向量检索和大模型生成
    2. 实现完整的RAG流程
    3. 处理文档添加和查询
    """
    def __init__(self):
        """
        初始化RAG核心协调器
        创建向量存储管理器和大模型管理器的实例
        """
        # 初始化向量存储管理器，用于管理FAISS向量数据库和BM25索引
        self.vector_store_manager = VectorStoreManager()
        # 初始化大模型管理器，用于调用不同的大模型API
        self.llm_manager = LLMManager()
        
        # 定义RAG提示模板，用于指导大模型如何基于上下文回答问题
        self.rag_template = """
        请根据以下上下文来回答问题。如果你不知道答案，就说你不知道，不要编造答案。
        
        上下文: {context}
        
        问题: {question}
        
        请提供准确、简洁且有帮助的回答。
        """
    
    def add_document_to_knowledge_base(self, file_path):
        """
        添加文档到知识库
        :param file_path: 文档路径
        :return: 是否成功
        """
        # 调用向量存储管理器添加文档（包括解析、分块、向量化、存储、BM25索引更新）
        result = self.vector_store_manager.add_document(file_path)
        return result
    
    def query_knowledge_base(self, question, model_type='openai', api_key=None, return_source=True, use_hybrid=True, alpha=0.5):
        """
        查询知识库的核心方法，实现完整的RAG流程
        :param question: 用户问题
        :param model_type: 模型类型（openai/zhipuai/deepseek）
        :param api_key: API密钥
        :param return_source: 是否返回源文档
        :param use_hybrid: 是否使用混合检索（向量+关键词）
        :param alpha: 混合检索中向量检索的权重（0-1）
        :return: 查询结果，包含回答和源文档
        """
        # 获取向量存储实例
        vector_store = self.vector_store_manager.get_vector_store()
        # 初始化源文档列表
        source_documents = []
        
        # 检查向量数据库是否可用
        if vector_store is None:
            return {
                'answer': '抱歉，知识库未初始化，无法回答您的问题。',
                'source_documents': source_documents
            }
        
        # 第一步：检索相关文档
        if use_hybrid:
            # 使用混合检索（向量+关键词）
            source_documents = self.vector_store_manager.hybrid_search(question, k=4, alpha=alpha)
        else:
            # 使用纯向量检索
            source_documents = self.vector_store_manager.similarity_search(question, k=4)
        
        # 初始化格式化源文档和回答
        formatted_sources = []
        answer = ""
        
        # 如果找到了相关文档
        if source_documents:
            # 第二步：提取所有检索到的文档内容
            relevant_contexts = [doc.page_content for doc in source_documents]
            
            # 第三步：将所有文档内容合并为上下文
            context = "\n".join(relevant_contexts)
            
            # 第四步：使用RAG模板构建提示词
            prompt = self.rag_template.format(context=context, question=question)
            
            # 第五步：构建消息列表，包含系统提示和用户问题
            messages = [
                {"role": "system", "content": "你是一个基于知识库信息回答问题的AI助手。请根据提供的上下文信息回答用户的问题。只返回与问题相关的内容，不要返回整个文档。"},
                {"role": "user", "content": prompt}
            ]
            
            # 第六步：调用大模型生成回答
            answer = self.llm_manager.chat(messages, model_type=model_type, api_key=api_key)
            
            # 格式化源文档信息，用于返回给前端显示
            for i, doc in enumerate(source_documents):
                doc_content = doc.page_content
                source_info = {
                    # 截取前150个字符，超过则添加省略号
                    'content': doc_content[:150] + '...' if len(doc_content) > 150 else doc_content,
                    # 获取文档元数据（如文件名、页码等）
                    'metadata': doc.metadata if hasattr(doc, 'metadata') else {},
                    # 文档索引号
                    'index': i + 1
                }
                formatted_sources.append(source_info)
        else:
            # 没有找到相关文档
            answer = "根据您提供的上下文，我无法回答这个问题。"
        
        # 返回回答和源文档
        return {
            'answer': answer,
            'source_documents': formatted_sources
        }