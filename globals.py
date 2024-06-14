import discord
import os
from discord.ext import commands, tasks
from dotenv import load_dotenv
import os


load_dotenv()
TOKEN = os.getenv('TOKEN')
PREFIX = '%'

intents = discord.Intents.default()
intents.members = True # get_member に必要
intents.message_content = True
intents.guilds = True
intents.voice_states = True
bot = commands.Bot(command_prefix=PREFIX, intents=intents) # 接続に使用するオブジェクト
VC = None

def is_admin(message):
    if message.guild:
        if message.author.guild_permissions.administrator:
            return True
    return False
