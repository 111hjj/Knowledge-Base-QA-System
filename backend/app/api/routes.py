from fastapi import APIRouter, Depends, UploadFile, File, Query, Body
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta
import os
import uuid
import logging

from pydantic import BaseModel

from app.database import get_db
from app.models.conversation import Conversation
from app.models.knowledge_file import KnowledgeFile
from app.ai_core import RAGCore

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["api"])


class AskRequest(BaseModel):
    question: str
    model_type: str = "openai"
    api_key: Optional[str] = None


class RateRequest(BaseModel):
    rating: int


class FeedbackRequest(BaseModel):
    rating: Optional[int] = None
    feedback_text: Optional[str] = None


class RagConfigRequest(BaseModel):
    k: int = 4
    threshold: float = 0.5


class SemanticSearchRequest(BaseModel):
    query: str


@router.get("/hello")
def hello():
    return {"message": "Hello, World! Welcome to AI Knowledge Base System."}


@router.get("/health-check")
def health_check():
    return {"status": "healthy", "message": "AI Knowledge Base Backend is running"}


@router.get("/test-db")
def test_db(db: Session = Depends(get_db)):
    try:
        db.query(Conversation.id).limit(1).scalar()
        return {"status": "success", "message": "数据库连接正常"}
    except Exception as e:
        logger.error(f"数据库连接测试失败: {str(e)}")
        return {"status": "error", "message": f"数据库连接失败: {str(e)}"}


@router.post("/upload")
async def upload_file(files: List[UploadFile] = File(...), db: Session = Depends(get_db)):
    try:
        upload_folder = os.getenv('UPLOAD_FOLDER', './uploads')
        os.makedirs(upload_folder, exist_ok=True)

        results = []
        for file in files:
            if not file.filename:
                continue

            filename = file.filename
            unique_filename = f"{uuid.uuid4()}_{filename}"
            file_path = os.path.join(upload_folder, unique_filename)

            content = await file.read()
            with open(file_path, "wb") as f:
                f.write(content)

            file_size = os.path.getsize(file_path)

            knowledge_file = KnowledgeFile(
                filename=filename,
                file_path=file_path,
                file_type=os.path.splitext(filename)[1][1:] if os.path.splitext(filename)[1] else 'unknown',
                file_size=file_size,
                status='uploaded',
                vector_stored=False
            )
            db.add(knowledge_file)
            db.commit()
            db.refresh(knowledge_file)

            try:
                rag_core = RAGCore()
                vector_result = rag_core.add_document_to_knowledge_base(file_path)
                knowledge_file.status = 'processed'
                knowledge_file.vector_stored = vector_result
                db.commit()
                results.append({
                    "status": "success",
                    "file_id": knowledge_file.id,
                    "filename": filename
                })
            except Exception as e:
                logger.error(f"处理文档 {filename} 时出错: {str(e)}")
                knowledge_file.status = 'processed'
                knowledge_file.vector_stored = False
                db.commit()
                results.append({
                    "status": "partial_success",
                    "file_id": knowledge_file.id,
                    "filename": filename,
                    "error": str(e)
                })

        return {
            "status": "success",
            "message": f"成功处理 {len(results)} 个文件",
            "results": results
        }
    except Exception as e:
        db.rollback()
        logger.error(f"处理文件上传请求时出错: {str(e)}")
        return {"status": "error", "message": f"处理文件上传请求时发生错误: {str(e)}"}


@router.post("/ask")
def ask_question(req: AskRequest, db: Session = Depends(get_db)):
    try:
        if not req.question:
            return {"status": "error", "message": "问题不能为空"}

        rag_core = RAGCore()
        result = rag_core.query_knowledge_base(
            question=req.question,
            model_type=req.model_type,
            api_key=req.api_key,
            return_source=True
        )

        conversation_id = None
        try:
            conversation = Conversation(
                question=req.question,
                answer=result['answer'],
                source_document=str(result.get('source_documents', [])),
                model_type=req.model_type,
                status='processing'
            )
            db.add(conversation)
            db.commit()
            db.refresh(conversation)
            conversation_id = conversation.id

            conversation.status = 'completed'
            db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"保存对话记录失败: {str(e)}")
            if conversation_id:
                try:
                    conv = db.query(Conversation).get(conversation_id)
                    if conv:
                        conv.status = 'failed'
                        db.commit()
                except Exception as inner_e:
                    logger.error(f"更新对话状态失败: {str(inner_e)}")

        return {
            "status": "success",
            "answer": result['answer'],
            "source_documents": result.get('source_documents', []),
            "conversation_id": conversation_id
        }
    except Exception as e:
        db.rollback()
        logger.error(f"处理提问请求时出错: {str(e)}")
        return {"status": "error", "message": f"处理提问请求时发生错误: {str(e)}"}


@router.get("/knowledge-files")
def list_knowledge_files(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    try:
        query = db.query(KnowledgeFile).order_by(KnowledgeFile.uploaded_at.desc())
        total = query.count()
        files = query.offset((page - 1) * per_page).limit(per_page).all()

        result = [f.to_dict() for f in files]
        pages = (total + per_page - 1) // per_page

        return {
            "status": "success",
            "files": result,
            "pagination": {
                "page": page,
                "pages": pages,
                "per_page": per_page,
                "total": total
            }
        }
    except Exception as e:
        logger.error(f"获取知识库文件列表失败: {str(e)}")
        return {"status": "error", "message": f"获取知识库文件列表失败: {str(e)}"}


@router.delete("/knowledge-files/{file_id}")
def delete_knowledge_file(file_id: int, db: Session = Depends(get_db)):
    try:
        knowledge_file = db.query(KnowledgeFile).filter(KnowledgeFile.id == file_id).first()
        if not knowledge_file:
            return {"status": "error", "message": "文件不存在"}

        file_path = knowledge_file.file_path
        if os.path.exists(file_path):
            os.remove(file_path)

        db.delete(knowledge_file)
        db.commit()
        return {"status": "success", "message": "文件已删除"}
    except Exception as e:
        db.rollback()
        logger.error(f"删除知识库文件失败: {str(e)}")
        return {"status": "error", "message": f"删除知识库文件失败: {str(e)}"}


@router.get("/conversations")
def list_conversations(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    try:
        query = db.query(Conversation).order_by(Conversation.created_at.desc())
        total = query.count()
        conversations = query.offset((page - 1) * per_page).limit(per_page).all()
        pages = (total + per_page - 1) // per_page

        return {
            "status": "success",
            "conversations": [conv.to_dict() for conv in conversations],
            "pagination": {
                "page": page,
                "pages": pages,
                "per_page": per_page,
                "total": total
            }
        }
    except Exception as e:
        logger.error(f"获取对话记录失败: {str(e)}")
        return {"status": "error", "message": f"获取对话记录失败: {str(e)}"}


@router.delete("/conversations/{conversation_id}")
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    try:
        conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
        if not conversation:
            return {"status": "error", "message": "对话记录不存在"}

        db.delete(conversation)
        db.commit()
        return {"status": "success", "message": "对话记录已删除"}
    except Exception as e:
        db.rollback()
        logger.error(f"删除对话记录失败: {str(e)}")
        return {"status": "error", "message": f"删除对话记录失败: {str(e)}"}


@router.post("/conversations/{conversation_id}/feedback")
def update_feedback(
    conversation_id: int,
    req: FeedbackRequest,
    db: Session = Depends(get_db)
):
    try:
        conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
        if not conversation:
            return {"status": "error", "message": "对话记录不存在"}

        if req.rating is not None:
            conversation.rating = req.rating
        if req.feedback_text is not None:
            conversation.feedback_text = req.feedback_text

        db.commit()
        return {"status": "success", "message": "反馈已更新"}
    except Exception as e:
        db.rollback()
        logger.error(f"更新反馈失败: {str(e)}")
        return {"status": "error", "message": f"更新反馈失败: {str(e)}"}


@router.post("/conversations/{conversation_id}/rate")
def update_rating(
    conversation_id: int,
    req: RateRequest,
    db: Session = Depends(get_db)
):
    try:
        if req.rating < 1 or req.rating > 5:
            return {"status": "error", "message": "评分值无效，必须在1-5之间"}

        conversation = db.query(Conversation).filter(Conversation.id == conversation_id).first()
        if not conversation:
            return {"status": "error", "message": "对话记录不存在"}

        conversation.rating = req.rating
        db.commit()
        return {"status": "success", "message": "评分已更新"}
    except Exception as e:
        db.rollback()
        logger.error(f"更新评分失败: {str(e)}")
        return {"status": "error", "message": f"更新评分失败: {str(e)}"}


@router.get("/conversations/search")
def search_conversations(query: str = Query(...), db: Session = Depends(get_db)):
    try:
        if not query:
            return {"status": "error", "message": "搜索关键词不能为空"}

        conversations = db.query(Conversation).filter(
            Conversation.question.contains(query) | Conversation.answer.contains(query)
        ).order_by(Conversation.created_at.desc()).limit(50).all()

        return {
            "status": "success",
            "conversations": [conv.to_dict() for conv in conversations]
        }
    except Exception as e:
        logger.error(f"搜索对话记录失败: {str(e)}")
        return {"status": "error", "message": f"搜索对话记录失败: {str(e)}"}


@router.post("/conversations/semantic-search")
def semantic_search_conversations(
    req: SemanticSearchRequest,
    db: Session = Depends(get_db)
):
    try:
        if not req.query:
            return {"status": "error", "message": "搜索关键词不能为空"}

        conversations = db.query(Conversation).filter(
            Conversation.question.contains(req.query) | Conversation.answer.contains(req.query)
        ).order_by(Conversation.created_at.desc()).limit(20).all()

        return {
            "status": "success",
            "conversations": [conv.to_dict() for conv in conversations]
        }
    except Exception as e:
        logger.error(f"语义搜索对话记录失败: {str(e)}")
        return {"status": "error", "message": f"语义搜索对话记录失败: {str(e)}"}


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    try:
        total_questions = db.query(Conversation).count()

        total_files = db.query(KnowledgeFile).count()
        total_conversations = total_questions
        completed_conversations = db.query(Conversation).filter(
            Conversation.status == 'completed'
        ).count()
        pending_conversations = db.query(Conversation).filter(
            Conversation.status.in_(['pending', 'processing'])
        ).count()
        pending_files = db.query(KnowledgeFile).filter(
            KnowledgeFile.status == 'pending'
        ).count()
        processed_files = db.query(KnowledgeFile).filter(
            KnowledgeFile.status == 'processed'
        ).count()

        return {
            "status": "success",
            "stats": {
                "total_files": total_files,
                "pending_files": pending_files,
                "processed_files": processed_files,
                "total_questions": total_questions,
                "total_conversations": total_conversations,
                "completed_conversations": completed_conversations,
                "pending_conversations": pending_conversations
            }
        }
    except Exception as e:
        logger.error(f"获取统计数据失败: {str(e)}")
        return {"status": "error", "message": f"获取统计数据失败: {str(e)}"}


@router.get("/rag-config")
def get_rag_config():
    return {
        "status": "success",
        "data": {
            "k": 4,
            "threshold": 0.5
        }
    }


@router.post("/rag-config")
def save_rag_config(req: RagConfigRequest):
    logger.info(f"RAG配置已更新: k={req.k}, threshold={req.threshold}")
    return {
        "status": "success",
        "message": "RAG配置已保存",
        "config": {"k": req.k, "threshold": req.threshold}
    }
