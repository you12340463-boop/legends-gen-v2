import discord
from discord.ext import commands
import asyncio
import json
import os
import time

class VouchSystem(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.pending_vouches = {}
        self.data_file = "vouch_data.json"
        self.load_data()

    def load_data(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.data = json.load(f)
        else:
            self.data = {"permBlocks": {}, "tempBlocks": {}, "ban_duration": 3600}

    def save_data(self):
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=4)

    def ensure_guild(self, guild_id):
        gid = str(guild_id)
        if gid not in self.data["permBlocks"]: self.data["permBlocks"][gid] = {}
        if gid not in self.data["tempBlocks"]: self.data["tempBlocks"][gid] = {}

    async def log_event(self, guild, embed):
        chan_id = self.bot.config.get('botConfig', {}).get('genBansChannelId')
        if chan_id:
            channel = guild.get_channel(int(chan_id))
            if channel: await channel.send(embed=embed)

    async def register_member_for_vouch(self, guild, member):
        gid, mid = str(guild.id), str(member.id)
        if gid not in self.pending_vouches: self.pending_vouches[gid] = {}
        if mid in self.pending_vouches[gid]: self.pending_vouches[gid][mid].cancel()

        async def countdown():
            await asyncio.sleep(300) # 5 min window
            if gid in self.pending_vouches and mid in self.pending_vouches[gid]:
                self.ensure_guild(gid)
                duration = self.data.get("ban_duration", 3600)
                expiry = int(time.time()) + duration
                self.data["tempBlocks"][gid][mid] = expiry
                self.save_data()
                
                embed = discord.Embed(title="🚫 Auto Gen-Ban", color=discord.Color.red(), timestamp=discord.utils.utcnow())
                embed.description = f"**{member}** banned from gen for 1 hour (No Vouch)."
                embed.add_field(name="User", value=f"{member.mention}")
                embed.add_field(name="Access Restored", value=f"<t:{expiry}:R>")
                await self.log_event(guild, embed)

                await asyncio.sleep(duration)
                if mid in self.data["tempBlocks"].get(gid, {}):
                    del self.data["tempBlocks"][gid][mid]
                    self.save_data()
                    unban_embed = discord.Embed(title="✅ Auto Unban", color=discord.Color.green())
                    unban_embed.description = f"Ban expired for **{member}**. Access restored."
                    await self.log_event(guild, unban_embed)
                
                del self.pending_vouches[gid][mid]

        self.pending_vouches[gid][mid] = asyncio.create_task(countdown())

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild: return
        v_channel = int(self.bot.config['botConfig'].get('vouchChannelId'))
        target_id = int(self.bot.config['botConfig'].get('vouchTargetId'))

        if message.channel.id == v_channel:
            if any(m.id == target_id for m in message.mentions):
                gid, mid = str(message.guild.id), str(message.author.id)
                if gid in self.pending_vouches and mid in self.pending_vouches[gid]:
                    self.pending_vouches[gid][mid].cancel()
                    del self.pending_vouches[gid][mid]
                    await message.add_reaction("✅")
                    
                    try:
                        embed = discord.Embed(
                            description="💖 **Vouch received! You are now safe.**",
                            color=0xFF69B4 # Pink
                        )
                        await message.author.send(embed=embed)
                    except: pass

async def setup(bot):
    await bot.add_cog(VouchSystem(bot))