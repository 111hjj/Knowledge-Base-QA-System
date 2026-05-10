from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import logging

from app.database import init_db
from app.api.routes import router

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="AI知识库系统", version="1.0.0")


@app.on_event("startup")
def startup():
    init_db()
    upload_folder = os.getenv('UPLOAD_FOLDER', './uploads')
    os.makedirs(upload_folder, exist_ok=True)
    vector_store_path = os.getenv('VECTOR_STORE_PATH', './faiss_index')
    os.makedirs(vector_store_path, exist_ok=True)
    logging.info("数据库表初始化完成")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
