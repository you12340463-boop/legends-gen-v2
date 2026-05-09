import discord
from discord.ext import commands
import time

class BanCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def get_vouch_cog(self):
        return self.bot.get_cog('VouchSystem')

    def get_emoji(self, name, default=''):
        emojis = self.bot.config.get('emojis', {})
        return emojis.get(name, default)

    @commands.command(name='checkban')
    async def checkban(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        vouch = self.get_vouch_cog()
        gid, mid = str(ctx.guild.id), str(member.id)
        
        bans_icon = self.get_emoji('bans', '🚫')
        timer_icon = self.get_emoji('timer', '⏳')
        unlock_icon = self.get_emoji('unlock_s', '✅')

        status = f"{unlock_icon} Not Banned"
        expiry = ""

        if mid in vouch.data["permBlocks"].get(gid, {}):
            status = f"{bans_icon} Permanently Banned"
        elif mid in vouch.data["tempBlocks"].get(gid, {}):
            ts = vouch.data["tempBlocks"][gid][mid]
            if time.time() < ts:
                status = f"{timer_icon} Temporarily Banned"
                expiry = f"\n**Access Restored:** <t:{int(ts)}:R>"

        embed = discord.Embed(title="Generator Access Check", color=0x001000)
        embed.set_author(name=member.display_name, icon_url=member.display_avatar.url)
        embed.add_field(name="Current Status", value=status, inline=False)
        if expiry: embed.description = expiry
        
        await ctx.reply(embed=embed)

    @commands.command(name='setbantime')
    @commands.has_permissions(administrator=True)
    async def setbantime(self, ctx, minutes: int):
        vouch = self.get_vouch_cog()
        vouch.data["ban_duration"] = minutes * 60
        vouch.save_data()
        await ctx.reply(f"✅ Auto-ban duration updated to **{minutes} minutes**.")

    @commands.command(name='unban')
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx, member: discord.Member = None):
        if not member: return await ctx.reply('Usage: $unban @user')
        vouch = self.get_vouch_cog()
        gid, mid = str(ctx.guild.id), str(member.id)
        
        removed = False
        if mid in vouch.data["permBlocks"].get(gid, {}):
            del vouch.data["permBlocks"][gid][mid]
            removed = True
        if mid in vouch.data["tempBlocks"].get(gid, {}):
            del vouch.data["tempBlocks"][gid][mid]
            removed = True

        if removed:
            vouch.save_data()
            embed = discord.Embed(title="✅ Manual Unban", color=discord.Color.green())
            embed.description = f"**{member}** unbanned by {ctx.author.mention}."
            await vouch.log_event(ctx.guild, embed)
            await ctx.reply(f"Successfully unbanned {member}.")
        else:
            await ctx.reply("User is not banned.")

async def setup(bot):
    await bot.add_cog(BanCommands(bot))