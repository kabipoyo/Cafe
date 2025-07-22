# voice_manager.py
import discord
from discord.ext import commands
from discord.utils import get

class VoiceManager(commands.Cog):
    """ボイス切断＋自動切断（通知は最後にコマンドを打ったテキストチャンネルへ）"""

    def __init__(self, bot):
        self.bot = bot
        # ギルドID → 最後にコマンドを打ったテキストチャンネル
        self.last_command_channel: dict[int, discord.TextChannel] = {}

    @commands.Cog.listener()
    async def on_ready(self):
        print(f'[VoiceManager] {self.bot.user} is ready.')

    @commands.Cog.listener()
    async def on_command(self, ctx: commands.Context):
        # DM は無視。ギルドがあるコマンドのみ記録
        if ctx.guild:
            self.last_command_channel[ctx.guild.id] = ctx.channel

    @commands.command(name='leave', aliases=['disconnect', 'dc', 'rm'])
    async def leave(self, ctx: commands.Context):
        """どこからでもVC切断＋BGMキュークリア＋通知"""
        vc: discord.VoiceClient = get(self.bot.voice_clients, guild=ctx.guild)
        if not vc or not vc.is_connected():
            return await ctx.send('Bot はどの通話にも接続していません。')

        # BGM Cog のキューをクリア
        bgm = self.bot.get_cog("BGM")
        if bgm and getattr(bgm, "audio_status", None):
            bgm.audio_status.queue.reset()

        # 切断
        await vc.disconnect()
        await ctx.send('ボイスチャンネルから切断しました。')

    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member,
                                    before: discord.VoiceState,
                                    after: discord.VoiceState):
        """誰もいなくなったら自動切断＋BGMキュークリア＋通知"""
        # 自身がいるVCを取得
        vc: discord.VoiceClient = get(self.bot.voice_clients, guild=member.guild)
        if not vc or not vc.is_connected():
            return

        channel = vc.channel
        # Botだけ残ったら
        if len(channel.members) == 1 and channel.members[0].id == self.bot.user.id:
            # キュークリア
            bgm = self.bot.get_cog("BGM")
            if bgm and getattr(bgm, "audio_status", None):
                bgm.audio_status.queue.reset()

            # 切断
            await vc.disconnect()

            # 通知チャンネルを選択
            guild = member.guild
            notif: discord.TextChannel | None = (
                self.last_command_channel.get(guild.id)
                or guild.system_channel
                or next(iter(guild.text_channels), None)
            )
            if notif:
                await notif.send('誰もいなくなったので、自動で切断しました。')

async def setup(bot):
    await bot.add_cog(VoiceManager(bot))
