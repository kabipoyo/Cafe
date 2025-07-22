import os
import random
import asyncio
import discord
from glob import glob
from discord.ext import commands

class AudioQueue(asyncio.Queue):
    def __init__(self):
        super().__init__(maxsize=0)
    def __getitem__(self, idx):
        return self._queue[idx]
    def to_list(self):
        return list(self._queue)
    def reset(self):
        self._queue.clear()

class AudioStatus:
    def __init__(self, bot, vc):
        self.bot = bot
        self.vc = vc
        self.queue = AudioQueue()
        self.ffmpeg_exec = os.path.join(
            os.path.dirname(__file__),
            'ffmpeg-master-latest-win64-gpl-shared',
            'bin', 'ffmpeg.exe'
        )
        self.playing = asyncio.Event()
        asyncio.create_task(self._player())

    async def add(self, path: str):
        await self.queue.put(path)

    async def _player(self):
        while True:
            self.playing.clear()
            try:
                track = await asyncio.wait_for(self.queue.get(), timeout=100)
            except asyncio.TimeoutError:
                return await self.leave()

            def _after(err):
                self.playing.set()

            source = discord.FFmpegPCMAudio(track, executable=self.ffmpeg_exec)
            # 音量0.5（デフォルトの半分）に設定
            volume_source = discord.PCMVolumeTransformer(source, volume=0.2)
            self.vc.play(volume_source, after=_after)

            title = os.path.splitext(os.path.basename(track))[0]
            await self.bot.change_presence(
                activity=discord.Activity(
                    type=discord.ActivityType.listening,
                    name=title
                )
            )
            await self.playing.wait()

    async def leave(self):
        self.queue.reset()
        if self.vc:
            await self.vc.disconnect()
            self.vc = None
        await self.bot.change_presence(status=discord.Status.online)

class BGM(commands.Cog):
    """Cog for shuffle-playing a directory of BGM tracks"""
    def __init__(self, bot):
        self.bot = bot
        base = "C:/Users/washi"
        # Directory with your soundtrack mp3s
        self.music_dir = os.path.join(base, 'Music', 'サウンドトラック', 'The Sound of Kirby Café 2')
        self.tracks = glob(os.path.join(self.music_dir, '*.mp3'))
        self.audio_status = None

    @commands.Cog.listener()
    async def on_ready(self):
        print(f'[BGM] {self.bot.user} is ready.')

    @commands.command(name='cafe')
    async def cafe(self, ctx):
        """Join your voice channel, shuffle and play the soundtrack."""
        if not ctx.author.voice:
            return await ctx.send('先にボイスチャンネルに参加してください。')

        if self.audio_status is None \
        or self.audio_status.vc is None \
        or not self.audio_status.vc.is_connected():
            channel = ctx.author.voice.channel
            vc = await channel.connect()
            self.audio_status = AudioStatus(self.bot, vc)

        random.shuffle(self.tracks)
        for track in self.tracks:
            await self.audio_status.add(track)

        await ctx.send('シャッフル再生を開始しました。')

async def setup(bot):
    await bot.add_cog(BGM(bot))
