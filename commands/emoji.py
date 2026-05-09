import discord
from discord.ext import commands
import json
import os
import re
import aiohttp

class EmojiSync(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name='emoji', description="Force sync all emojis from config to the current server")
    @commands.has_permissions(manage_emojis=True)
    async def emoji_sync(self, ctx):
        if ctx.interaction:
            await ctx.interaction.response.defer()
        else:
            await ctx.trigger_typing()
        
        config_emojis = self.bot.config.get('emojis', {})
        # Pre-populate some emojis if they are missing
        required_emojis = {
            "star": "<a:Star:1460922712380801220>",
            "ne_axe": "<a:NeAxe:146092271314803372>",
            "giveaway": "<a:giveaway:1459600179341819914>",
            "books": "<a:Books_:1460910322125639868>",
            "ticket": "<a:ticket:1460922719616106579>",
            "line": "<a:line:1464543751497060402>",
            "s_yellow": "<a:s_yellow:146483906486787401>",
            "hearts_blue": "<a:hearts_blue:1459782040021897398>"
        }
        for k, v in required_emojis.items():
            if k not in config_emojis:
                config_emojis[k] = v
        
        synced_count = 0
        updated_config = False
        
        async with aiohttp.ClientSession() as session:
            for key, emoji_str in config_emojis.items():
                match = re.search(r'<(a?):([^:]+):(\d+)>', emoji_str)
                if match:
                    is_animated = bool(match.group(1))
                    name = match.group(2)
                    emoji_id = match.group(3)
                    
                    # Construct direct URL to emoji image
                    extension = "gif" if is_animated else "png"
                    url = f"https://cdn.discordapp.com/emojis/{emoji_id}.{extension}"
                    
                    try:
                        async with session.get(url) as resp:
                            if resp.status == 200:
                                image_data = await resp.read()
                                # Check if emoji with same name already exists to avoid duplicates
                                existing = discord.utils.get(ctx.guild.emojis, name=name)
                                if existing:
                                    # If exists, just update config with this server's emoji info
                                    new_str = f"<{ 'a' if existing.animated else '' }:{existing.name}:{existing.id}>"
                                else:
                                    # Upload new emoji
                                    new_emoji = await ctx.guild.create_custom_emoji(name=name, image=image_data)
                                    new_str = f"<{ 'a' if new_emoji.animated else '' }:{new_emoji.name}:{new_emoji.id}>"
                                    synced_count += 1
                                
                                # Always update config to point to the local server's emoji
                                self.bot.config['emojis'][key] = new_str
                                updated_config = True
                            else:
                                print(f"❌ Failed to download emoji {name} from {url}: status {resp.status}")
                    except Exception as e:
                        print(f"❌ Error syncing {name}: {e}")

        if updated_config:
            with open('config.json', 'w') as f:
                json.dump(self.bot.config, f, indent=2)
            await ctx.send(f"✅ Force synced {synced_count} new emojis and updated config.json with local IDs.")
        else:
            await ctx.send("❌ Failed to sync any emojis. Please check logs.")

async def setup(bot):
    await bot.add_cog(EmojiSync(bot))
