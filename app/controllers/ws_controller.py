from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from ..services.telemetria import telemetria_service
from ..services.auth import SECRET_KEY, ALGORITHM
import jwt

router = APIRouter(tags=["WebSocket"])

@router.websocket("/ws/telemetria")
async def websocket_telemetria(websocket: WebSocket):
    # Proteção de Rota WS
    token = websocket.cookies.get("access_token")
    if not token:
        await websocket.close(code=1008, reason="Token ausente")
        return
        
    try:
        if token.startswith("Bearer "):
            token = token[7:]
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if not payload.get("sub"):
            raise ValueError()
    except Exception:
        await websocket.close(code=1008, reason="Token inválido")
        return

    # Se autenticado, aceita a conexão
    await telemetria_service.conectar(websocket)
    try:
        while True:
            # Mantem loop vivo
            _ = await websocket.receive_text()
    except WebSocketDisconnect:
        await telemetria_service.desconectar(websocket)
