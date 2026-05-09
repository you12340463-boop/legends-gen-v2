import discord
from discord.ext import commands
import os

class InventoryCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.stock_paths = {
            "Freemium Vault": {
                "Mc_Bedrock": "stock/Mc_Bedrock.txt",
                "Xbox": "stock/Xbox.txt",
                "Cape": "stock/Cape.txt",
                "Minecraft": "stock/Minecraft.txt",
                "Steam": "stock/Steam.txt",
                "Crunchyroll": "stock/Crunchyroll.txt" 
            },
            "Booster Vault": {
                "Donut": "bosststock/Donut.txt",
                "Unbanned": "booststock/Unbanned.txt"
            },
            "Premium Vault": {
                "Mcfa": "paidstock/Mcfa.txt",
            }
        }

    def get_emoji(self, name, default='📦'):
        emojis = self.bot.config.get('emojis', {})
        return emojis.get(name, default)

    def get_stock_count(self, file_path):
        try:
            if not os.path.exists(file_path): return 0
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = [line for line in f.read().splitlines() if line.strip()]
            return len(lines)
        except:
            return 0

    @commands.command(name='stock')
    async def stock(self, ctx):
        warden_emoji = self.get_emoji('warden', '<:warden:1428643359785750600>')
        embed = discord.Embed(title=f'**{warden_emoji} WardenCloud Inventory Status {warden_emoji}**', color=0x001000)
        embed.description = '**```Active inventory stock```**'
        
        vault_emojis = {
            "Freemium Vault": self.get_emoji('free_vault', '<a:free:1428657081048895528>'),
            "Booster Vault": self.get_emoji('booster', '<a:bosst:1428618472102821978>'),
            "Premium Vault": self.get_emoji('paid', '<a:paid:1428720677707321544>')
        }

        for vault, services in self.stock_paths.items():
            value = ""
            for service, path in services.items():
                emoji = self.get_emoji('s_yellow', '<a:s_yellow:146483906486787401>')
                count = self.get_stock_count(path)
                value += f"**{emoji} `{service}` → [ {count} Units ]**\n"
            
            embed.add_field(name=f"**{vault_emojis.get(vault, '')} {vault}**", value=value or "Empty", inline=False)
        
        embed.set_footer(text='WardenCloud Inventory | Storage System')
        await ctx.send(embed=embed)

    @commands.command(name='removestock')
    @commands.has_permissions(administrator=True)
    async def removestock(self, ctx, service: str = None):
        if not service:
            return await ctx.reply("Please provide a service name or 'all'.")
        
        service_lower = service.lower()
        paths_to_clear = []
        
        if service_lower == 'all':
            for vault_services in self.stock_paths.values():
                paths_to_clear.extend(vault_services.values())
        else:
            for vault_services in self.stock_paths.values():
                for s_name, s_path in vault_services.items():
                    if s_name.lower() == service_lower:
                        paths_to_clear.append(s_path)
        
        if not paths_to_clear:
            return await ctx.reply(f"No stock files found for '{service}'.")
        
        for p in paths_to_clear:
            if os.path.exists(p):
                with open(p, 'w', encoding='utf-8') as f:
                    f.truncate(0)
        
        tick_emoji = self.get_emoji('tick', '✅')
        await ctx.reply(f"{tick_emoji} Successfully cleared {len(paths_to_clear)} stock file(s).")

async def setup(bot):
    await bot.add_cog(InventoryCommands(bot))
