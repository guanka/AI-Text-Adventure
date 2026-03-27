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
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print("警告：未设置 OPENROUTER_API_KEY，LLM 功能将不可用")
        print("请在 .env 文件中设置 API Key 或通过 /api/llm/init 端点初始化")
    else:
        initialize_llm(api_key)

    uvicorn.run(app, host="0.0.0.0", port=8000)
