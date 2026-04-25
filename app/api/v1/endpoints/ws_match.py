from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.core.redis_client import redis_client
import asyncio

router = APIRouter()

QUEUE_NAME = "match_queue"

active_connections = {}   # user_id → websocket
pending_matches = {}      # user_id → partner_id
accepted = {}             # user_id → True/False
active_chats = {}         # user_id → partner_id


async def match_timeout(user1, user2):
    await asyncio.sleep(30)

    if not accepted.get(user1) or not accepted.get(user2):
        ws1 = active_connections.get(user1)
        ws2 = active_connections.get(user2)

        if ws1:
            await ws1.send_text("Match timed out ⏳")
        if ws2:
            await ws2.send_text("Match timed out ⏳")

        redis_client.rpush(QUEUE_NAME, user1)
        redis_client.rpush(QUEUE_NAME, user2)

        pending_matches.pop(user1, None)
        pending_matches.pop(user2, None)
        accepted.pop(user1, None)
        accepted.pop(user2, None)


@router.websocket("/ws/match/{user_id}")
async def websocket_match(websocket: WebSocket, user_id: int):
    await websocket.accept()

    try:
        active_connections[user_id] = websocket

        # Add to queue
        redis_client.rpush(QUEUE_NAME, user_id)

        # Try match
        if redis_client.llen(QUEUE_NAME) >= 2:
            user1 = int(redis_client.lpop(QUEUE_NAME))
            user2 = int(redis_client.lpop(QUEUE_NAME))

            ws1 = active_connections.get(user1)
            ws2 = active_connections.get(user2)

            if ws1 and ws2:
                pending_matches[user1] = user2
                pending_matches[user2] = user1

                await ws1.send_text(f"Match request from user {user2}")
                await ws2.send_text(f"Match request from user {user1}")

                asyncio.create_task(match_timeout(user1, user2))

        # 🔥 LISTEN LOOP WITH KEEP-ALIVE
        while True:
            try:
                # wait max 25 sec for message
                data = await asyncio.wait_for(websocket.receive_text(), timeout=25)

                # ACCEPT
                if data.lower() == "accept":
                    accepted[user_id] = True
                    partner = pending_matches.get(user_id)

                    if partner and accepted.get(partner):
                        active_chats[user_id] = partner
                        active_chats[partner] = user_id

                        await active_connections[user_id].send_text("Match confirmed 🎉")
                        await active_connections[partner].send_text("Match confirmed 🎉")

                # REJECT
                elif data.lower() == "reject":
                    partner = pending_matches.get(user_id)

                    await websocket.send_text("You rejected the match")
                    if partner in active_connections:
                        await active_connections[partner].send_text("Match rejected")

                    redis_client.rpush(QUEUE_NAME, user_id)
                    redis_client.rpush(QUEUE_NAME, partner)

                    pending_matches.pop(user_id, None)
                    pending_matches.pop(partner, None)
                    accepted.pop(user_id, None)
                    accepted.pop(partner, None)

                # CHAT
                else:
                    partner = active_chats.get(user_id)

                    if partner and partner in active_connections:
                        await active_connections[partner].send_text(
                            f"User {user_id}: {data}"
                        )

            except asyncio.TimeoutError:
                # 🔥 KEEP CONNECTION ALIVE
                await websocket.send_text("ping")

    except WebSocketDisconnect:
        active_connections.pop(user_id, None)
        pending_matches.pop(user_id, None)
        accepted.pop(user_id, None)
        active_chats.pop(user_id, None)