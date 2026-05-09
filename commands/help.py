import discord
from discord.ext import commands

class GeneralHelp(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def get_emoji(self, name, default=''):
        """Helper to get custom emojis from the config file."""
        emojis = self.bot.config.get('emojis', {})
        return emojis.get(name, default)

    @commands.command(name='help')
    async def help_cmd(self, ctx):
        # Fetch Emojis
        ice_cube = self.get_emoji('ice_cube', '🧊')
        globe = self.get_emoji('globe', '🌐')
        gold = self.get_emoji('gold', '💰')
        paid = self.get_emoji('paid', '💎')
        stock = self.get_emoji('stock', '📦')
        restock = self.get_emoji('restock', '🔄')
        moderation = self.get_emoji('Moderation', '🛡️')
        ban_hammer = self.get_emoji('ban_hammer', '🔨')
        unlock_s = self.get_emoji('unlock_s', '🔓')
        bans_icon = self.get_emoji('bans', '🚫')
        stop_sign = self.get_emoji('stop_sign', '🛑')
        books = self.get_emoji('books', '📚')
        search = self.get_emoji('search', '🔍')

        embed = discord.Embed(
            title=f"{ice_cube} Legends Generator Help Panel", 
            color=0x001000,
            timestamp=discord.utils.utcnow()
        )
        embed.description = "Below are the commands available for the generator system."
        
        # Generation
        embed.add_field(name=f"{globe}  |  Account Generation", value=(
            f"{gold} `$free <service>          →  Free tier account`\n"
            f"{paid} `$vip <service>           →  Paid tier account`"
        ), inline=False)
        
        # Management
        embed.add_field(name=f"{stock}  |  Stock & Inventory", value=(
            f"{stock} `$stock                   →  Check available stock`\n"
            f"{restock} `$restock <service>      →  Add stock to a service`"
        ), inline=False)
        
        # Security
        embed.add_field(name=f"{moderation}  |  Security & Bans", value=(
            f"{ban_hammer} `$ban <user>              →  Perm block from gen`\n"
            f"{unlock_s} `$unban <user>            →  Unblock from gen`\n"
            f"{bans_icon} `$checkban <user>         →  Check ban status/timer`\n"
            f"{stop_sign} `$setbantime <min>       →  Change auto-ban length`"
        ), inline=False)
        
        # Status
        embed.add_field(name=f"{books}  |  Utility", value=(
            f"{search} `$cstatus                 →  Verify custom status`"
        ), inline=False)

        embed.set_footer(text=f"Requested by {ctx.author}", icon_url=ctx.author.display_avatar.url)
        
        await ctx.reply(embed=embed)

async def setup(bot):
    await bot.add_cog(GeneralHelp(bot))