import os
import random
import asyncio
import discord
from discord.ext import commands

class RandomAudioCog(commands.Cog, name='random_audio'):
    """
    1分ごとにフォルダ内のランダムな音声を再生／停止する機能を持つCog。
    """

    def __init__(self, bot):
        self.bot = bot
        self.ffmpeg = os.path.join(
            os.path.dirname(__file__),
            'ffmpeg-master-latest-win64-gpl-shared',
            'bin',
            'ffmpeg.exe'
        )
        # ランダム再生用フォルダ
        self.folder = os.path.join(os.path.dirname(__file__), 'exercise')
        self.files = [os.path.join(self.folder, f) for f in os.listdir(self.folder)]
        self.vc = None
        self.task = None

    @commands.Cog.listener()
    async def on_ready(self):
        print(f'[RandomAudio] {self.bot.user} is ready.')

    async def _ensure_voice(self, ctx):
        if ctx.author.voice is None:
            await ctx.send('先にボイスチャンネルに参加してください。')
            return False
        channel = ctx.author.voice.channel
        if self.vc is None or not self.vc.is_connected():
            self.vc = await channel.connect()
        return True

    @commands.command(name='randomstart', aliases=['randomplay'])
    async def random_start(self, ctx):
        """１分おきにランダムな音声を再生し始める."""
        if not await self._ensure_voice(ctx):
            return
        if self.task and not self.task.done():
            return await ctx.send('すでにランダム再生中です。')
        self.task = asyncio.create_task(self._loop_play(ctx))
        await ctx.send('ランダム再生を開始しました。')

    @commands.command(name='randomstop')
    async def random_stop(self, ctx):
        """ランダム再生を停止する."""
        if self.task:
            self.task.cancel()
            self.task = None
            # 再生中なら止めておく
            if self.vc and self.vc.is_playing():
                self.vc.stop()
            await ctx.send('ランダム再生を停止しました。')
        else:
            await ctx.send('現在ランダム再生は動作していません。')

    async def _loop_play(self, ctx):
        try:
            while True:
                # フォルダからランダム選択
                f = random.choice(self.files)
                # もし再生中なら一旦停止
                if self.vc.is_playing():
                    self.vc.stop()
                # 再生
                src = discord.FFmpegPCMAudio(f, executable=self.ffmpeg)
                self.vc.play(src)
                await ctx.send(f'🔊 ランダム再生: `{os.path.basename(f)}`')
                # 1分待機
                await asyncio.sleep(60)
        except asyncio.CancelledError:
            # タスクがキャンセルされたら再生停止して終了
            if self.vc and self.vc.is_playing():
                self.vc.stop()
            return

async def setup(bot):
    await bot.add_cog(RandomAudioCog(bot))
