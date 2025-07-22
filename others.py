from discord.ext import commands

def change_log():
    text = "Ver.1.0\n"
    text+= "まともにしたので初投稿です\n"
    return text
    text = "Ver.1.0β\n"
    text+= "discord.py 2.3.2 に対応しました\n"
    return text
    text = "Ver.1.0α\n"
    text+= "初投稿です\n"
    return text

class Others(commands.Cog, name='others'):
    """Utility commands and error handling"""
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        print(f'[Others] {self.bot.user} is ready.')

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        # Catch and log command errors
        await ctx.send(f'エラー: {error}')
        print(error)

    @commands.command(name='log')
    async def log(self, ctx):
        """Shows change log"""
        await ctx.send(change_log())

    @commands.command(name='sd')
    @commands.is_owner()
    async def sd(self, ctx):
        """Shutdown the bot (owner only)"""
        await ctx.bot.close()
        print("Bye!!")

    @commands.command(name='ping')
    async def ping(self, ctx):
        """Ping command for testing"""
        await ctx.send('pong')

async def setup(bot):
    await bot.add_cog(Others(bot))
