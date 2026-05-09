import discord
from discord.ext import commands, tasks
import json
import os
import asyncio
import datetime
import aiohttp
import re

# Load config
try:
    with open('config.json', 'r') as f:
        config_data = json.load(f)
except Exception:
    config_data = {}

class MyBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        intents.presences = True
        super().__init__(command_prefix='$', intents=intents, help_command=None)
        self.config = config_data
        self.bot_settings = self.config.get('botConfig', {})
        self.gen_channel_id = int(self.bot_settings.get('genChannelId', '1448293260308250684'))
        self.logs_channel_id = int(self.bot_settings.get('logsChannelId', '1448293304138469516'))
        self.status_text = "Legends Drops : Best Generator"
        self.status_role_id = int(self.bot_settings.get('statusRoleId', 1459169395354898545))
        self.vouch_system = None

    async def setup_hook(self):
        print("🔍 Loading extensions...")
        for filename in os.listdir('./commands'):
            if filename.endswith('.py') and filename != '__init__.py':
                try:
                    await self.load_extension(f'commands.{filename[:-3]}')
                    print(f"✅ Loaded: {filename}")
                except Exception as e:
                    print(f"❌ Failed to load {filename}: {e}")
        self.vouch_system = self.get_cog('VouchSystem')

    async def on_ready(self):
        print(f'✅ Bot is ready! Logged in as {self.user}')
        await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="Legends Drops"))
        try:
            print("🔄 Syncing commands...")
            synced = await self.tree.sync()
            print(f"✅ Synced {len(synced)} command(s)")
        except Exception as e:
            print(f"❌ Failed to sync commands: {e}")

    async def on_message(self, message):
        if message.author.bot:
            return
        
        # self.vouch_system and hasattr(self.vouch_system, 'handle_message'):
        #    await self.vouch_system.handle_message(message)

        if message.content.startswith('$'):
            await self.process_commands(message)

    async def on_presence_update(self, before, after):
        if after.bot or not after.guild:
            return
        
        custom_status = next((a for a in after.activities if isinstance(a, discord.CustomActivity)), None)
        has_target_status = custom_status and custom_status.state and self.status_text in custom_status.state
        
        role = after.guild.get_role(self.status_role_id)
        if not role:
            return

        log_channel = self.get_channel(self.logs_channel_id)
        
        try:
            if has_target_status and role not in after.roles:
                await after.add_roles(role)
                # print(f"✅ Added role to {after}")
                if log_channel and hasattr(log_channel, 'send'):
                    await log_channel.send(f"✅ **{after}** set correct status → role added")
            elif not has_target_status and role in after.roles:
                await after.remove_roles(role)
                # print(f"❌ Removed role from {after}")
                if log_channel and hasattr(log_channel, 'send'):
                    await log_channel.send(f"❌ **{after}** removed/changed status → role removed")
        except Exception as e:
            print(f"⚠️ Role update failed for {after}: {e}")

bot = MyBot()

if __name__ == "__main__":
    token = config_data.get('botConfig', {}).get('token') or os.environ.get("DISCORD_TOKEN")
    bot.run(token)
