import discord
from discord.ext import commands

class HelpCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='genhelp')
    async def genhelp(self, ctx):
        emojis = self.bot.config.get('emojis', {})
        bot_settings = self.bot.config.get('botConfig', {})
        
        star = emojis.get('star', '<a:Star:1460922712380801220>')
        ne_axe = emojis.get('ne_axe', '<a:NeAxe:1464865271293415504>')
        zapdos = emojis.get('zapdos', '<a:zapdos:1464839080708804714>')
        tick = emojis.get('tick', '<a:tick:1464839087264632943>')
        giveaway = emojis.get('giveaway', '<a:giveaway:1464864650532225187>')
        line = emojis.get('line', '<a:line:1464839068776005859>')
        books = emojis.get('books', '<a:Books_:1464837575826083883>')
        cross = emojis.get('cross', '<a:cross:1464839093765800092>')
        ticket = emojis.get('ticket', '<a:ticket:1464839097750388930>')
        warning = emojis.get('warning', '<a:Warningggg:1464839102544220273>')
        
        ticket_channel_id = bot_settings.get('ticketChannelId')
        commands_channel_id = bot_settings.get('commandsChannelId')
        
        ticket_mention = f"<#{ticket_channel_id}>" if ticket_channel_id else "(No Access)"
        commands_mention = f"<#{commands_channel_id}>" if commands_channel_id else "(⤿🛠️│ᴄᴏᴍᴍᴀɴᴅᴢ﹒੭)"

        embed = discord.Embed(color=0x0000FF)
        embed.description = (
            f"# {star} **How to Access Free Generator** {star}\n"
            "Follow these simple steps to get access to the **Free Generator!**\n\n"
            f"{ne_axe} **Step 1**\n"
            "Set your custom status to:\n"
            "```\nLegends Drops : Best Generator\n```\n"
            f"{zapdos} **Step 2**\n"
            f"Go to ({commands_mention}) and type:\n"
            "```\n$cstatus\n```\n"
            f"{tick} **Step 3**\n"
            f"You're done! {giveaway} You now have access to the **Free Gen.**\n"
            f"{line}{line}{line}{line}{line}{line}\n\n"
            " \n"
            f"{books} **Important Notes**\n"
            f"{cross} Don't ping any staff for this.\n"
            f"{ticket} Need help? Create a ticket in ({ticket_mention}).\n"
            f"{warning} Improper custom status = No access granted."
        )
        embed.set_footer(text="Powered by Legends", icon_url=self.bot.user.avatar.url if self.bot.user.avatar else None)
        embed.timestamp = discord.utils.utcnow()
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(HelpCommands(bot))
