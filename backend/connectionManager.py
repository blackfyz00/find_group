from fastapi import WebSocket
from typing import Dict, List

class ConnectionManager:
    def __init__(self):
        # Словарь, где ключ — id комнаты (int), а значение — список активных сокетов
        self.active_connections: Dict[int, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, room_id: int):
        """Принимает соединение и регистрирует его в конкретной комнате."""
        await websocket.accept()
        if room_id not in self.active_connections:
            self.active_connections[room_id] = []
        self.active_connections[room_id].append(websocket)

    def disconnect(self, websocket: WebSocket, room_id: int):
        """Удаляет сокет из списка активных при закрытии вкладки или потере связи."""
        if room_id in self.active_connections:
            self.active_connections[room_id].remove(websocket)
            # Если в комнате больше нет людей, удаляем саму комнату из словаря
            if not self.active_connections[room_id]:
                del self.active_connections[room_id]

    async def broadcast_to_room(self, room_id: int, message: dict):
        """Отправляет сообщение всем, кто сейчас находится в данной комнате."""
        if room_id in self.active_connections:
            for connection in self.active_connections[room_id]:
                try:
                    # send_json автоматически превратит словарь Python в JSON-строку
                    await connection.send_json(message)
                except Exception:
                    # Если отправить не удалось (сокет "протух"), просто пропускаем
                    pass