# AI Game Server

FastAPI 后端服务

## 启动

```bash
pip install -r requirements.txt
python -m server.main
```

## API 文档

启动后访问 http://localhost:8000/docs 查看 Swagger 文档

## API 端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `/` | GET | 服务状态 |
| `/api/game/start` | POST | 开始新游戏 |
| `/api/game/choice` | POST | 提交选择 |
| `/api/game/command` | POST | 发送命令 |
| `/api/game/status/{session_id}` | GET | 获取状态 |
