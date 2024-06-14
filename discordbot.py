import asyncio
import random
from datetime import datetime, timedelta
from glob import glob
from docs import *
from globals import *

@bot.event
async def on_ready():
    await bot.add_cog(__BGM(bot=bot))
    await bot.add_cog(__others(bot=bot))
    print(bot.user.name)  # Botの名前
    print(bot.user.id)  # ID
    print(discord.__version__)  # discord.pyのバージョン
    await bot.change_presence(status=discord.Status.online)

class AudioQueue(asyncio.Queue):
    def __init__(self):
        super().__init__(0)         #再生キューの上限を設定しない
    def __getitem__(self, idx):
        return self._queue[idx]     #idx番目を取り出し
    def to_list(self):
        return list(self._queue)    #キューをリスト化
    def reset(self):
        self._queue.clear()         #キューのリセット


class AudioStatus:
    def __init__(self, vc):
        self.vc = vc                                #自分が今入っているvc
        self.queue = AudioQueue()                   #再生キュー
        self.path = os.path.dirname(__file__)
        self.playing = asyncio.Event()
        asyncio.create_task(self.playing_task())

    #曲の追加
    async def add_audio(self, path):
        await self.queue.put(path)

    #曲の再生（再生にはffmpegが必要）
    async def playing_task(self):
        while True:
            self.playing.clear()
            try:
                path = await asyncio.wait_for(self.queue.get(), timeout = 100)
            except asyncio.TimeoutError:
                asyncio.create_task(self.leave())
            self.vc.play(discord.FFmpegPCMAudio(executable=self.path+'/ffmpeg-master-latest-win64-gpl-shared/bin/ffmpeg.exe', source=path), after = self.play_next)
            self.bgminfo = path
            activity = discord.Activity(name=self.show_title(), type=discord.ActivityType.listening)
            await bot.change_presence(activity=activity)
            await self.playing.wait()

    #playing_taskの中で呼び出される
    #再生が終わると次の曲を再生する
    def play_next(self, err=None):
        self.bgminfo = None
        self.playing.set()
        return

    #vcから切断
    async def leave(self):
        self.queue.reset()  #キューのリセット
        if self.vc:
            await bot.change_presence(status=discord.Status.online)
            await self.vc.disconnect()
            self.vc = None
        return

    def show_queue(self):
        return self.queue.to_list()

    def show_title(self):
        return self.bgminfo[self.bgminfo.rfind('\\')+1:self.bgminfo.rfind('.')]


class __BGM(commands.Cog, name= 'BGM'):  # BGMという名前でCogを定義する

    def search_audiofiles(self):
        if len(self.music_list) == 0:
            self.music_list = glob(self.Mdir+'*.mp3')
        return

    def shuffle_audiofiles(self):
        random.shuffle(self.music_list)
        return

    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self.path = os.path.dirname(__file__)
        self.Mdir = "D:/Music/サウンドトラック/The Sound of Kirby Café 2/"
        self.music_list = []
        self.audio_status = None
        self.search_audiofiles()

    # 予め決めておいた音楽ファイルを再生する
    @commands.command()
    async def cafe(self, ctx):
        """connect to voice chat and play music"""
        global Audio_queue
        if (ctx.author.voice is None):  # 送信者がボイスチャンネルにいなければエラーを返す
            await ctx.send(f'{ctx.author.mention} ボイスチャンネルが見つかりません')
            return
        if ((self.audio_status is None) or (self.audio_status.vc is None)):
            voice_channel = ctx.author.voice.channel.id
            vc = await bot.get_channel(voice_channel).connect()
            self.audio_status = AudioStatus(vc)
        # 曲をシャッフルしてキューに追加
        self.shuffle_audiofiles()
        for music_path in self.music_list:
            await self.audio_status.add_audio(music_path)
        print(self.audio_status.show_queue())
        return

    # botをボイスチャンネルから切断する
    @commands.command()
    async def rm(self, ctx):
        """disconnect from voice chat"""
        await self.audio_status.leave()
        return


class __others(commands.Cog, name= 'others'):

    def __init__(self, bot):
        super().__init__()
        self.bot = bot

    @commands.command()
    async def log(self, ctx):
        """Shows change log"""
        await ctx.send(change_log())

    @commands.command()
    @commands.is_owner()
    async def sd(self, ctx):
        """(owner) Shutdown me"""
        await ctx.bot.close()
        print("Bye!!")


# botの接続と起動
bot.run(TOKEN)
