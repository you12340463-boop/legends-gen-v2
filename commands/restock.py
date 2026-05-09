import discord
from discord.ext import commands
import aiohttp
import os

# Internal configuration for file paths
STOCK_PATHS = {
    "Freemium": {
        "MCFA": "stock/MCFA.txt",
        "Xbox_Gamepass": "stock/Xbox_Gamepass.txt",
        "Xbox_Hits": "stock/Xbox_Hits.txt",
        "Fortnite": "stock/Fortnite.txt",
        "Crunchyroll": "stock/Crunchyroll.txt",
        "ULP": "stock/ULP.txt",
        "Paramounts": "stock/Paramounts.txt",
        "Netflix": "stock/Netflix.txt",
        "HBO_Max": "stock/HBO_Max.txt",
        "MS_Balance": "stock/MS_Balance.txt",
        "Disney": "stock/Disney.txt",
        "Valorant": "stock/Valorant.txt",
        "Capcut": "stock/Capcut.txt",
        "Filmora": "stock/Filmora.txt",
        "Spotify": "stock/Spotify.txt",
        "PSN": "stock/PSN.txt",
        "Nord_VPN": "stock/Nord_VPN.txt",
        "Fake_Address": "stock/Fake_Address.txt",
        "Twitter": "stock/Twitter.txt",
        "Facebook": "stock/Facebook.txt",
        "VCC_Unchecked": "stock/VCC_Unchecked.txt"
    },
    "Premium": {
        "VCC_Checked": "paidstock/VCC_Checked.txt",
        "Fortnite_Exclusive": "paidstock/Fortnite_Exclusive.txt",
        "Xbox_Ultimate": "paidstock/Xbox_Ultimate.txt",
        "Streamlabs": "paidstock/Streamlabs.txt",
        "Plex_TV": "paidstock/Plex_TV.txt",
        "Twinki": "paidstock/Twinki.txt",
        "Scribd": "paidstock/Scribd.txt",
        "Extreme_VPN": "paidstock/Extreme_VPN.txt",
        "VPN_Proxy_Master": "paidstock/VPN_Proxy_Master.txt",
        "Picsart_Pro": "paidstock/Picsart_Pro.txt",
        "Hotmail_Hits": "paidstock/Hotmail_Hits.txt",
        "Deezer": "paidstock/Deezer.txt",
        "Roblox": "paidstock/Roblox.txt",
        "MS_Rewards": "paidstock/MS_Rewards.txt",
        "Ubisoft": "paidstock/Ubisoft.txt",
        "Multiple_Games": "paidstock/Multiple_Games.txt",
        "Steam": "paidstock/Steam.txt",
        "Supercell": "paidstock/Supercell.txt",
        "EA_Sports": "paidstock/EA_Sports.txt",
        "Duolingo": "paidstock/Duolingo.txt",
        "Telegram": "paidstock/Telegram.txt",
        "Instagram": "paidstock/Instagram.txt",
        "Riot_Games": "paidstock/Riot_Games.txt",
        "Tiktok": "paidstock/Tiktok.txt",
        "NBA": "paidstock/NBA.txt",
        "Garena": "paidstock/Garena.txt",
        "Epic_Games": "paidstock/Epic_Games.txt"
    }
}

class RestockCommand(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Your designated notification channel
        self.NOTIFICATION_CHANNEL_ID = 1474724286911483915

    def get_emoji(self, name, default=''):
        emojis = self.bot.config.get('emojis', {})
        return emojis.get(name, default)

    @commands.command(name='restock')
    @commands.has_permissions(administrator=True)
    async def restock(self, ctx, vault: str = None, service: str = None):
        if not vault or not service:
            return await ctx.reply("❌ **Usage:** `$restock <free/premium> <service>` + attach .txt")

        # Normalize vault name
        v_input = vault.lower()
        if v_input in ["free", "freemium"]:
            target_vault = "Freemium"
        elif v_input == "premium":
            target_vault = "Premium"
        else:
            return await ctx.reply(f"❌ Invalid vault: `{vault}`. Use `free` or `premium`.")

        # Match service path
        target_path = None
        found_service_name = None
        for s_name, s_path in STOCK_PATHS[target_vault].items():
            if s_name.lower() == service.lower():
                target_path = s_path
                found_service_name = s_name
                break

        if not target_path:
            return await ctx.reply(f"❌ Service `{service}` not found in **{target_vault}**.")
        
        if not ctx.message.attachments:
            return await ctx.reply("❌ Please attach a `.txt` file.")
        
        try:
            attachment = ctx.message.attachments[0]
            async with aiohttp.ClientSession() as session:
                async with session.get(attachment.url) as resp:
                    content = await resp.text()
            
            # Clean empty lines and count
            new_lines = [line.strip() for line in content.splitlines() if line.strip()]
            num_added = len(new_lines)

            if num_added == 0:
                return await ctx.reply("❌ The attached file is empty.")

            # Ensure folder exists and append
            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            with open(target_path, 'a', encoding='utf-8') as f:
                f.write("\n".join(new_lines) + "\n")
                
            await ctx.send(f"✅ Successfully added **{num_added}** accounts to **{found_service_name}**!")

            # --- SEND NOTIFICATION TO SPECIFIC CHANNEL (NO PINGS) ---
            notify_channel = self.bot.get_channel(self.NOTIFICATION_CHANNEL_ID)
            if notify_channel:
                restock_emoji = self.get_emoji('restock', '🔄')
                star = self.get_emoji('star', '⭐')
                
                embed = discord.Embed(
                    title=f"{restock_emoji} New Restock Update",
                    description=f"{star} **{found_service_name}** has been updated in the shop!",
                    color=0x00FF00
                )
                embed.add_field(name="Category", value=target_vault, inline=True)
                embed.add_field(name="New Stock", value=f"`+{num_added}` accounts", inline=True)
                embed.set_footer(text="Legends Drops | Automated Inventory System")
                
                # Send the embed without any message content (no pings)
                await notify_channel.send(embed=embed)

        except Exception as e:
            await ctx.reply(f"⚠️ Restock failed: {e}")

async def setup(bot):
    await bot.add_cog(RestockCommand(bot))