"""文档处理器模块
包含所有类型文档的处理逻辑
"""
import os
from typing import List
from langchain.schema import Document
from langchain_community.document_loaders import (
    PyPDFLoader, PDFPlumberLoader, Docx2txtLoader
)


class DocumentProcessor:
    """文档处理器基类"""
    
    def load_document(self, file_path: str) -> List[Document]:
        """加载文档的抽象方法，子类必须实现"""
        raise NotImplementedError("子类必须实现load_document方法")


class TxtProcessor(DocumentProcessor):
    """处理TXT文档的类"""

    def load_document(self, file_path: str) -> List[Document]:
       
        # 移除文件检查，直接尝试打开
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 处理BOM标记和清理内容
        if content.startswith('\ufeff'):
            content = content[1:]
        
        # 仅保留可打印字符和换行符
        content = ''.join(char for char in content if char.isprintable() or char in '\n\r\t')

        # 创建Document对象
        return [Document(
            page_content=content,
            metadata={
                'source': file_path,
                'filename': os.path.basename(file_path),
                'file_size': os.path.getsize(file_path),
                'encoding': 'utf-8'
            }
        )]


class PDFProcessor(DocumentProcessor):
    """处理PDF文档的类"""

    def load_document(self, file_path: str) -> List[Document]:
        # 直接使用PyPDFLoader，不尝试其他加载器
        loader = PyPDFLoader(file_path=file_path)
        return loader.load()


class DocxProcessor(DocumentProcessor):
    """DOCX文档处理器"""

    def load_document(self, file_path: str) -> List[Document]:
        # 直接使用Docx2txtLoader
        return Docx2txtLoader(file_path).load()
