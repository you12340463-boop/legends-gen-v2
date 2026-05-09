import discord
from discord.ext import commands, tasks
import json
import os

class StatusRole(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot_settings = self.bot.config.get('botConfig', {})
        self.FREE_GEN_ROLE_ID = int(bot_settings.get('statusRoleId', 1459169395354898545))
        self.TARGET_STATUS = "Legends Drops : Best Generator"
        self.LOG_CHANNEL_ID = int(bot_settings.get('logsChannelId', 1448293304138469516))
        self.check_status_loop.start()

    def cog_unload(self):
        self.check_status_loop.cancel()

    def get_emoji(self, name, default=''):
        emojis = self.bot.config.get('emojis', {})
        return emojis.get(name, default)

    @tasks.loop(minutes=5)
    async def check_status_loop(self):
        await self.bot.wait_until_ready()
        for guild in self.bot.guilds:
            role = guild.get_role(self.FREE_GEN_ROLE_ID)
            log_channel = guild.get_channel(self.LOG_CHANNEL_ID)
            if not role:
                continue

            async for member in guild.fetch_members(limit=None):
                if member.bot:
                    continue
                
                has_status = False
                for activity in member.activities:
                    if isinstance(activity, discord.CustomActivity):
                        if activity.state and self.TARGET_STATUS in activity.state:
                            has_status = True
                            break
                
                try:
                    if has_status and role not in member.roles:
                        await member.add_roles(role)
                        # if log_channel:
                        #    success = self.get_emoji('success', '✅')
                        #    await log_channel.send(f"{success} **{member}** got Free Gen role (status matched).")
                    
                    elif not has_status and role in member.roles:
                        await member.remove_roles(role)
                        # if log_channel:
                        #    warning = self.get_emoji('warning', '⚠️')
                        #    await log_channel.send(f"{warning} **{member}** lost Free Gen role (status removed/offline).")
                except Exception as e:
                    print(f"⚠️ Role update failed for {member}: {e}")

    @commands.command(name='cstatus')
    async def cstatus(self, ctx):
        role = ctx.guild.get_role(self.FREE_GEN_ROLE_ID)
        warning_emoji = self.get_emoji('warning', '⚠️')
        success_emoji = self.get_emoji('success', '✅')
        tick_emoji = self.get_emoji('tick', '✅')
        blue_heart = "<a:hearts_blue:1447650186691350538>"

        if not role:
            embed = discord.Embed(title=f"{warning_emoji} Role Not Found", color=discord.Color.red())
            embed.description = "Please check the Free Gen role ID."
            return await ctx.reply(embed=embed)

        member = ctx.author
        has_status = False
        for activity in member.activities:
            if isinstance(activity, discord.CustomActivity):
                if activity.state and self.TARGET_STATUS in activity.state:
                    has_status = True
                    break

        if has_status:
            if role not in member.roles:
                await member.add_roles(role)
            
            # Using the hearts_blue emoji from config if available, otherwise fallback
            hb_emoji = self.get_emoji('hearts_blue', blue_heart)
            
            embed = discord.Embed(color=0x2ecc71)
            embed.description = (
                f"{hb_emoji} **Status Verified!**\n\n"
                f"{tick_emoji} **Success!** You have the correct status.\n"
                "Role has been added/verified.\n\n"
                "Keep this status to keep the role!"
            )
            await ctx.reply(embed=embed)
        else:
            if role in member.roles:
                await member.remove_roles(role)
            
            embed = discord.Embed(title=f"{warning_emoji} Verification Failed", color=discord.Color.red())
            embed.description = (
                "**To get the role, you must:**\n"
                "1. Be **Online, Idle, or DND** (Not Invisible/Offline)\n"
                "2. Have this exact text in your Custom Status:\n"
                f"```\n{self.TARGET_STATUS}\n```"
            )
            await ctx.reply(embed=embed)

async def setup(bot):
    await bot.add_cog(StatusRole(bot))
