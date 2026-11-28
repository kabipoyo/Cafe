import os
import discord
from datetime import datetime
from discord.ext import commands

class SingleAudio(commands.Cog, name='single_audio'):
    """Play, seek, and stop a single MP3 without disconnecting."""
    def __init__(self, bot):
        self.bot = bot
        self.ffmpeg_executable = os.path.join(
            os.path.dirname(__file__),
            'ffmpeg-master-latest-win64-gpl-shared',
            'bin',
            'ffmpeg.exe'
        )
        self.audio_file = "C:/Users/washi/Videos/バチコン/salmon_run_grill.mp3"
        self.vc = None
        self.current_position = 0.0
        self.play_start_time = None

    @commands.Cog.listener()
    async def on_ready(self):
        print(f'[SingleAudio] {self.bot.user} is ready.')

    async def connect(self, ctx) -> bool:
        if ctx.author.voice is None:
            await ctx.send('先にボイスチャンネルに参加してください。')
            return False
        channel = ctx.author.voice.channel
        if self.vc is None or not self.vc.is_connected():
            self.vc = await channel.connect()
        return True

    @commands.command(name='play', aliases=['start'])
    async def play(self, ctx):
        """Play from start."""
        if not await self.connect(ctx):
            return
        if self.vc.is_playing():
            self.vc.stop()
        self.current_position = 0.0
        self.play_start_time = datetime.now()
        opts = {'before_options': '-ss 0', 'options': '-vn'}
        src = discord.FFmpegPCMAudio(
            self.audio_file,
            executable=self.ffmpeg_executable,
            **opts
        )
        volume_source = discord.PCMVolumeTransformer(src, volume=1.0)
        self.vc.play(volume_source)
        await ctx.send('最初から再生を開始しました。')

    @commands.command(name='seek')
    async def seek(self, ctx, offset: float):
        """Relative seek (seconds)."""
        if not await self.connect(ctx):
            return
        # Update current position with elapsed playback
        if self.vc and self.play_start_time:
            elapsed = (datetime.now() - self.play_start_time).total_seconds()
            self.current_position += elapsed
            if self.vc.is_playing():
                self.vc.stop()
        # Compute new position
        new_pos = max(self.current_position + offset, 0.0)
        self.current_position = new_pos
        self.play_start_time = datetime.now()
        opts = {'before_options': f'-ss {new_pos}', 'options': '-vn'}
        src = discord.FFmpegPCMAudio(
            self.audio_file,
            executable=self.ffmpeg_executable,
            **opts
        )
        self.vc.play(src)
        ms = int(abs(offset) * 1000)
        verb = '進めました' if offset >= 0 else '戻しました'
        await ctx.send(f'{ms}ms {verb} 現在 {int(self.current_position * 1000)}ms から再生中です。')

    @commands.command(name='stop')
    async def stop(self, ctx):
        """Stop playback."""
        if self.vc and self.vc.is_playing():
            # Update current position with elapsed playback
            if self.play_start_time:
                elapsed = (datetime.now() - self.play_start_time).total_seconds()
                self.current_position += elapsed
            self.vc.stop()
            await ctx.send('再生を停止しました。')
        else:
            await ctx.send('再生中の音声はありません。')

async def setup(bot):
    await bot.add_cog(SingleAudio(bot))
