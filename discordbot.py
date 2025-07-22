import asyncio
from globals import bot, TOKEN

async def main():
    # List of cog extensions to load
    initial_extensions = (
        'bgm',
        'others',
        'single_audio',
        'random_audio',
        'voice_manager',
    )
    for ext in initial_extensions:
        try:
            await bot.load_extension(ext)
            print(f'Loaded extension: {ext}')
        except Exception as e:
            print(f'Failed to load {ext}: {e}')

    # Start the bot and ensure clean shutdown
    try:
        await bot.start(TOKEN)
    finally:
        await bot.close()

if __name__ == '__main__':
    asyncio.run(main())
