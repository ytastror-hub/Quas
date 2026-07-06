import os
import discord
import random
from discord.ext import commands
from datetime import datetime, timedelta

# --- الإعدادات ---
intents = discord.Intents.default()
intents.message_content = True
intents.presences = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

ALLOWED_CHANNEL_IDS = [1523325684498563244, 1523325684498563245, 1523515227910701146]
OWNER_ROLE_ID = 1523325683344998515
CREATOR_ROLE_ID = 1523325683344998516
BOOSTER_ROLE_ID = 1523325683294670945
PREMIUM_ROLE_ID = 1523498644702101644

user_cooldowns = {}

def get_accounts(service):
    try:
        with open(f"{service}.txt", "r") as f:
            return [line.strip() for line in f.readlines() if line.strip()]
    except FileNotFoundError:
        return []

def has_status(member):
    for activity in member.activities:
        if isinstance(activity, discord.CustomActivity):
            if activity.name and "Blaze Cloud On Top" in activity.name:
                return True
    return False

@bot.check
async def globally_check(ctx):
    return ctx.channel.id in ALLOWED_CHANNEL_IDS

# --- الأوامر المودرن ---

@bot.command()
async def stock(ctx):
    services = ["minecraft", "hytale", "steam"]
    embed = discord.Embed(title="📦 | مخزون الحسابات الحالي", description="إليك حالة الحسابات المتاحة لدينا:", color=0x7289da)
    embed.set_thumbnail(url=bot.user.avatar.url)
    for service in services:
        count = len(get_accounts(service))
        embed.add_field(name=f"🎮 {service.upper()}", value=f"عدد الحسابات: **{count}**", inline=True)
    embed.set_footer(text="Blaze Cloud System")
    await ctx.send(embed=embed)

@bot.command()
async def gen(ctx, service: str = None):
    if not has_status(ctx.author):
        return await ctx.send("🚫 | يجب وضع `Blaze Cloud On Top` في حالتك!")

    user_role_ids = [role.id for role in ctx.author.roles]
    is_admin = (OWNER_ROLE_ID in user_role_ids) or (CREATOR_ROLE_ID in user_role_ids)
    
    if not is_admin:
        now = datetime.now()
        if ctx.author.id in user_cooldowns:
            last_gen = user_cooldowns[ctx.author.id]
            if now - last_gen < timedelta(minutes=60):
                remaining = int((timedelta(minutes=60) - (now - last_gen)).total_seconds() // 60)
                return await ctx.send(f"⏳ | يرجى الانتظار **{remaining}** دقيقة للسحب مرة أخرى.")

    if not service:
        return await ctx.send("⚠️ | يرجى تحديد الخدمة: `!gen [minecraft/hytale/steam]`")

    service = service.lower()
    if (service == "steam" and PREMIUM_ROLE_ID not in user_role_ids) or \
       (service == "hytale" and BOOSTER_ROLE_ID not in user_role_ids):
        return await ctx.send("🔒 | هذه الخدمة تتطلب رتبة خاصة!")

    accounts = get_accounts(service)
    if not accounts:
        return await ctx.send("📉 | عذراً، المخزون فارغ حالياً!")

    account = accounts.pop(0) if service == "minecraft" else random.choice(accounts)
    if service == "minecraft":
        with open("minecraft.txt", "w") as f: f.write("\n".join(accounts))

    if not is_admin:
        user_cooldowns[ctx.author.id] = datetime.now()
    
    embed = discord.Embed(title="🎉 | تم السحب بنجاح!", description=f"تم استخراج حساب **{service.upper()}** لك:", color=0x9b59b6)
    embed.add_field(name="🔑 الحساب:", value=f"||`{account}`||", inline=False)
    embed.set_footer(text="يرجى الحفاظ على سرية الحساب")
    
    try:
        await ctx.author.send(embed=embed)
        await ctx.send(f"✅ | تم إرسال الحساب في الخاص يا {ctx.author.mention}")
    except discord.Forbidden:
        await ctx.send("⚠️ | **يرجى فتح الخاص (DMs) لاستلام الحساب!**")

bot.run(os.environ.get('TOKEN'))