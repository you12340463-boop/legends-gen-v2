import discord
from discord.ext import commands
import os
import datetime
import random

class GenerationCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        bot_settings = self.bot.config.get('botConfig', {})
        # Mapping for easy lookup from config
        self.services_config = {
            "free": {
                "channel_id": int(bot_settings.get('genChannelId', 1448293260308250684)),
                "services": {
                    "minecraft": "stock/Minecraft.txt",
                    "steam": "stock/Steam.txt",
                    "crunchyroll": "stock/Crunchyroll.txt",
                    "mc_bedrock": "stock/Mc_Bedrock.txt",
                    "xbox": "stock/Xbox.txt",
                    "cape": "stock/Cape.txt"
                }
            },
            "booster": {
                "channel_id": int(bot_settings.get('boosterChannelId', 1448293261688045630)),
                "services": {
                    "donut": "bosststock/Donut.txt",
                    "unbanned": "booststock/Unbanned.txt"
                }
            },
            "vip": {
                "channel_id": int(bot_settings.get('vipChannelId', 1448293263541801175)),
                "services": {
                    "mcfa": "paidstock/Mcfa.txt"
                }
            }
        }

    def get_emoji(self, name, default=''):
        emojis = self.bot.config.get('emojis', {})
        return emojis.get(name, default)

    def get_account(self, file_path):
        if not os.path.exists(file_path): return None
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = [line for line in f.read().splitlines() if line.strip()]
            if not lines: return None
            account = lines.pop(0)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines) + ('\n' if lines else ''))
            return account
        except:
            return None

    async def run_gen(self, ctx, tier, service_name):
        config = self.services_config[tier]
        cross_emoji = self.get_emoji('cross', '❌')
        arrow_emoji = self.get_emoji('arrow_arrow', '➡')
        red_excl = self.get_emoji('red_excl', '🚨')
        s_yellow = self.get_emoji('s_yellow', '⭐')
        mail_emoji = self.get_emoji('mail', '📧')
        pwd_emoji = self.get_emoji('password', '🔑')
        success_emoji = self.get_emoji('success', '✅')
        upload_emoji = self.get_emoji('upload', '📤')

        if ctx.channel.id != config["channel_id"]:
            embed = discord.Embed(title=f"{cross_emoji} Wrong Channel", color=0xff0000)
            embed.description = f"**{arrow_emoji} Please use this command only in <#{config['channel_id']}> Stick to the designated channel to use this command.**"
            return await ctx.reply(embed=embed)

        if not service_name:
            embed = discord.Embed(title=f"{cross_emoji} Missing Service", color=0xff0000)
            embed.description = f"**{arrow_emoji} Please specify a service. Check `$stock` for available options.**"
            return await ctx.reply(embed=embed)
        
        service_name = service_name.lower()
        file_path = config["services"].get(service_name)
        
        if not file_path:
            embed = discord.Embed(title=f"{red_excl} Service does not exist.", color=0xff0000)
            embed.description = f"**{arrow_emoji} Please check `$stock` for the existing services\n\nEnsure the service name is correct and try again.**"
            return await ctx.reply(embed=embed)

        vouch = self.bot.get_cog('VouchSystem')
        if vouch and vouch.is_blocked(ctx.guild, ctx.author.id):
            embed = discord.Embed(title=f"{cross_emoji} Gen Access Blocked", color=0xff0000)
            embed.description = f"**{arrow_emoji} You are temporarily blocked from using generator commands.**\n\n**Reason:** You did not vouch in time.\n\n**Appeal here:** <#1428026858624258051>"
            return await ctx.reply(embed=embed)

        account = self.get_account(file_path)
        if not account:
            embed = discord.Embed(title=f"{red_excl} Out of Stock", color=0xff0000)
            embed.description = f"**{arrow_emoji} Sorry, this service is currently out of stock.**"
            return await ctx.reply(embed=embed)

        # Register for vouch requirement
        if vouch:
            vouch.pending.setdefault(str(ctx.guild.id), {})[str(ctx.author.id)] = {
                "time": datetime.datetime.now(),
                "service": service_name
            }

        try:
            email, password = account.split(':', 1)
            dm_embed = discord.Embed(title=f"{s_yellow} Your Account is Here {s_yellow}", color=0x00ff00)
            dm_embed.add_field(name=f"{mail_emoji} Email", value=f"||`{email}`||", inline=True)
            dm_embed.add_field(name=f"{pwd_emoji} Password", value=f"||`{password}`||", inline=True)
            dm_embed.add_field(name=f"{s_yellow} Combo", value=f"||```\n{account}\n```||", inline=False)
            dm_embed.add_field(name=f"{red_excl} **Vouch Requirement**", value="**We kindly request your vouch!\nhttps://discord.com/channels/1428026856917045310/1448293271377018921**", inline=False)
            await ctx.author.send(embed=dm_embed)
            
            pub_embed = discord.Embed(title=f"{success_emoji} Account Generated!", color=0x00ff00)
            pub_embed.description = f"**{upload_emoji} Your account has been sent to your DMs.**\n\n" \
                                    f"**{s_yellow} New account generated by {ctx.author.mention}**\n" \
                                    f"**{s_yellow} Service generated: {service_name}**\n" \
                                    f"**{s_yellow} Please vouch in <#1448293271377018921> or else you will be blocked from the gen**"
            await ctx.reply(embed=pub_embed)
        except Exception:
            embed = discord.Embed(title=f"{red_excl} Error", color=0xff0000)
            embed.description = f"**{arrow_emoji} Unable to retrieve account. Please try again later.**"
            await ctx.reply(embed=embed)

    @commands.command(name='free')
    async def free(self, ctx, service: str = None):
        await self.run_gen(ctx, "free", service)

    @commands.command(name='bosst')
    async def bosst(self, ctx, service: str = None):
        await self.run_gen(ctx, "booster", service)

    @commands.command(name='vip')
    async def vip(self, ctx, service: str = None):
        await self.run_gen(ctx, "vip", service)

async def setup(bot):
    await bot.add_cog(GenerationCommands(bot))
