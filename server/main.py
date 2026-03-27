import os
from dotenv import load_dotenv
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from server.api.routes import app
from server.game.story import initialize_llm

load_dotenv()

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    try:
        initialize_llm()
    except Exception as e:
        print(f"LLM 初始化失败: {e}")
        exit(1)

    uvicorn.run(app, host="0.0.0.0", port=8000)
