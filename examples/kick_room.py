import asyncio
from breadq import QBReaderClient

async def get_ids(room: str) -> list[str]:
    client = QBReaderClient(
        room=room,
        username="room_cleaner",
    )

    loop = asyncio.get_running_loop()
    result_future = loop.create_future()

    async def handle_join(msg):
        bot_id = client.user_id
        online_ids = [
            user_id
            for user_id, info in msg["players"].items()
            if info.get("online") and user_id != bot_id
        ]
        if not result_future.done():
            result_future.set_result(online_ids)

    client.on("connection-acknowledged", handle_join)
    start_task = asyncio.create_task(client.start())
    ids = await result_future
    await client.close()

    return ids

async def join_and_leave(room: str, user_id: str):
    client = QBReaderClient(
        room=room,
        username="room_cleaner",
        user_id=user_id,
    )

    async def on_connect(msg):
        await client.close()

    client.on("connection-acknowledged", on_connect)

    try:
        await client.start()
    except Exception:
        pass


async def remove_players(room: str, player_ids: list[str]):
    tasks = []
    for pid in player_ids:
        tasks.append(asyncio.create_task(join_and_leave(room, pid)))
        await asyncio.sleep(0.05)

    await asyncio.gather(*tasks, return_exceptions=True)

async def clear_room(room_name):
    try:
        ids = await asyncio.wait_for(get_ids(room_name), timeout=1.0)
    except asyncio.TimeoutError:
        print("Timeout while fetching player IDs")
        ids = []

    print(len(ids), "players in", room_name)

    try:
        await asyncio.wait_for(remove_players(room_name, ids), timeout=1.0)
    except asyncio.TimeoutError:
        print("Timeout while removing players")

    print(len(ids), "players kicked from", room_name)

async def main():
    name = input("Enter room name to clear: ")
    await clear_room(name)

if __name__ == "__main__":
    asyncio.run(main())

"""
    Room Clearer
    First, it joins the room, getting a list of all user_ids. Then, it adds a bunch of bot accounts witht he same ids to kick the people.

    Seriously don't be an asshole, it really reflects on you that you find enjoyment in annoying others.
    Nobody is sitting here thinking you are cool. Not a single person is even impressed.
"""

