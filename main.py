Here's the complete `main.py` for a FastAPI backend for the VIP Chat Suite:

```python
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import List, Dict
import json
import uuid
import datetime
from pydantic import BaseModel

app = FastAPI(title="VIP Chat Suite", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Data models
class Message(BaseModel):
    content: str
    sender: str
    timestamp: str
    message_id: str

class User(BaseModel):
    username: str
    user_id: str
    is_vip: bool = False

# Connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.users: Dict[str, User] = {}

    async def connect(self, websocket: WebSocket, user: User):
        await websocket.accept()
        self.active_connections[user.user_id] = websocket
        self.users[user.user_id] = user

    def disconnect(self, user_id: str):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        if user_id in self.users:
            del self.users[user_id]

    async def send_personal_message(self, message: str, user_id: str):
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections.values():
            await connection.send_text(message)

manager = ConnectionManager()

# WebSocket endpoint
@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    user = manager.users.get(user_id)
    if not user:
        await websocket.close(code=1008)
        return
    
    await manager.connect(websocket, user)
    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            if message_data.get("type") == "chat":
                message = Message(
                    content=message_data["content"],
                    sender=user.username,
                    timestamp=str(datetime.datetime.now()),
                    message_id=str(uuid.uuid4())
                )
                
                await manager.broadcast(message.json())
                
    except WebSocketDisconnect:
        manager.disconnect(user_id)
        await manager.broadcast(json.dumps({
            "type": "notification",
            "content": f"{user.username} has left the chat",
            "timestamp": str(datetime.datetime.now())
        }))

# REST endpoints
@app.post("/register")
async def register_user(user: User):
    if not user.user_id:
        user.user_id = str(uuid.uuid4())
    manager.users[user.user_id] = user
    return {"status": "success", "user_id": user.user_id}

@app.get("/users")
async def get_connected_users():
    return {"users": list(manager.users.values())}

@app.get("/messages/history")
async def get_message_history():
    # In a real app, this would fetch from a database
    return {"messages": []}

@app.get("/")
async def root():
    return {"message": "VIP Chat Suite API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```