import asyncio
from breadq import QBReaderClient

async def main():
    client = QBReaderClient(
        room="test3",
        username="idle_bot",
        user_id="idle_bot",
        debug_mode=False
    )
    async def print_the(msg):
        print(msg)
    client.on("connection-acknowledged", print_the)

    await client.start()

if __name__ == "__main__":
    asyncio.run(main())
