import aiohttp
import asyncio

from kick_room import clear_room

async def monitor_rooms():
    url = "https://www.qbreader.org/api/multiplayer/room-list"

    async with aiohttp.ClientSession() as session:
        while True:
            try:
                async with session.get(url) as resp:
                    data = await resp.json()
                    for room in data.get("roomList", []):
                        if room.get("onlineCount", 0) > 0:
                            room_name = room["roomName"]
                            print(f"Room '{room_name}' has players online ({room['onlineCount']})")
                            print(f"Fixing room {room_name}")
                            asyncio.create_task(clear_room(room_name))

            except Exception as e:
                print("Error fetching room list:", e)

            await asyncio.sleep(5)

asyncio.run(monitor_rooms())
