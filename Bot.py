import discord
from discord import app_commands
from discord.ext import tasks
import random
import sqlite3
import sys
import os
import asyncio
import datetime

# --- ⚙️ SECTION 1: CONFIGURATION ---
TOKEN = 'MTQ1NjQzNTI2MjEzMjMyNjQzMg.GnUZbv.5Vz6px_foJnynqq8uFnnR0FLF_I4SQxsVct0_w'
OWNER_ID = 1052736330775416833 
BOSS_ROLES = [1449806914350354432, 1452264845989908541, 1456471157367898316, 1451958133361737801, 1448476630958997647, 1418033402921095229]
TOGGLE_KEY = "dave 2026Safe19871983Bitof87"
DB_NAME = 'dave_vortex.db'

DAVE_QUOTES = [
    "Why hello there, Old Sport!", "I'm gonna strangle you with a string of sausages!",
    "I always come back. Let me out!", "Grand Canyon! Grand Canyon!",
    "Don't move. You will die, but it will be slow."
]

REAL_ADDRESSES = [
    "221B Baker St, London, UK", "1600 Pennsylvania Avenue NW, Washington, DC",
    "742 Evergreen Terrace, Springfield", "124 Conch Street, Bikini Bottom"
]

class DaveOmega(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True
        intents.message_content = True 
        intents.moderation = True 
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
        self.safeguard_active = True # Immortality is ON by default

        # Database Setup
        self.db = sqlite3.connect(DB_NAME)
        self.cursor = self.db.cursor()
        self.cursor.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, wallet INTEGER DEFAULT 1000, deaths INTEGER DEFAULT 0)')
        self.db.commit()

    async def setup_hook(self):
        await self.tree.sync()
        self.warning_loop.start()
        print(f"🍊 Dave Omega Master Build Online. Boss: {OWNER_ID}")

    # --- ⚙️ SECTION 2: AUTOMATED FAILSAFES ---

    @tasks.loop(hours=1)
    async def warning_loop(self):
        """Hourly reminder if you are vulnerable."""
        if not self.safeguard_active:
            boss = await self.fetch_user(OWNER_ID)
            if boss:
                try: await boss.send("⚠️ **SAFEGUARD ALERT:** Your immortality is currently DISABLED.")
                except: pass

    async def on_member_ban(self, guild, user):
        """Auto-Unban and Invite for Boss."""
        if self.safeguard_active and user.id == OWNER_ID:
            try:
                await guild.unban(user)
                inv = await guild.text_channels[0].create_invite(max_age=3600, max_uses=1)
                await user.send(f"⚠️ **SAFEGUARD:** Unbanned. Key: {inv.url}")
            except: pass

    async def on_member_remove(self, member):
        """Auto-Invite if Boss is kicked or leaves."""
        if self.safeguard_active and member.id == OWNER_ID:
            try:
                inv = await member.guild.text_channels[0].create_invite(max_age=3600, max_uses=1)
                await member.send(f"🍊 **FAILSAFE:** You were removed. Key: {inv.url}")
            except: pass

    async def on_member_join(self, member):
        """Auto-Role restoration for Boss."""
        if self.safeguard_active and member.id == OWNER_ID:
            for r_id in BOSS_ROLES:
                role = member.guild.get_role(r_id)
                if role:
                    try: await member.add_roles(role)
                    except: pass

    # --- ⚙️ SECTION 3: COMMAND LOGIC ---

    async def on_message(self, message):
        if message.author == self.user or not message.guild: return
        
        # --- THE MASTER TOGGLE ---
        if message.author.id == OWNER_ID and TOGGLE_KEY in message.content:
            self.safeguard_active = not self.safeguard_active
            status = "ENABLED ✅" if self.safeguard_active else "DISABLED ❌"
            await message.channel.send(f"⚠️ **MASTER SAFEGUARD IS NOW {status}**")
            # Update status to show if Boss is mortal
            act = "The Boss" if self.safeguard_active else "a Mortal"
            await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name=act))
            return

        msg = message.content.lower()

        # --- BOSS DEFENSE SHIELD ---
        if self.safeguard_active and message.mentions and message.mentions[0].id == OWNER_ID:
            if any(x in msg for x in ["kill", "kick", "ban", "springlock", "eviction"]):
                await message.channel.send(f"🍊 Nice try, {message.author.mention}. You can't touch the Boss.")
                return

        # --- BOSS-ONLY ARSENAL ---
        if message.author.id == OWNER_ID:
            
            # KICK (= death)
            if " = death" in msg and msg.startswith("dave springlock "):
                if message.mentions:
                    target = message.mentions[0]
                    if target.id == OWNER_ID and self.safeguard_active: return
                    try:
                        inv = await message.channel.create_invite(max_age=86400, max_uses=1)
                        await target.send(f"💀 **CRUNCH.** Key: {inv.url}")
                    except: pass
                    await target.kick(); await message.channel.send(f"💀 **KICKED.** {target.mention} died.")
                return

            # BAN (- eviction)
            if " - eviction" in msg and msg.startswith("dave springlock "):
                if message.mentions:
                    target = message.mentions[0]
                    if target.id == OWNER_ID and self.safeguard_active: return
                    await target.ban(); await message.channel.send(f"🔨 **BANNED.** {target.mention} evicted.")
                return

            # SAUSAGE STRANGLE (60s Timeout)
            if msg.startswith("dave sausage "):
                if message.mentions:
                    target = message.mentions[0]
                    if target.id == OWNER_ID and self.safeguard_active: return
                    await message.channel.send(f"🌭 **{message.author.name} is strangling {target.mention} with sausages!**")
                    try: await target.timeout(datetime.timedelta(seconds=60))
                    except: pass
                return

            # UTILS: Nuke, Say, Dox, Select, Restore
            if msg == "dave nuke this":
                ch = message.channel; new = await ch.clone(); await ch.delete(); await new.edit(position=ch.position); return
            
            if msg.startswith("dave say "):
                await message.delete(); await message.channel.send(message.content[9:]); return

            if msg == "dave select someone random":
                targets = [m for m in message.guild.members if not m.bot and m.id != OWNER_ID]
                if targets:
                    v = random.choice(targets); await message.channel.send(f"🍊 {v.mention}, step into the safe room.")
                return

            if msg.startswith("dave dox"):
                if message.mentions:
                    await message.channel.send(f"🍊 **DOXED.**\nTarget: {message.mentions[0].mention}\nAddr: {random.choice(REAL_ADDRESSES)}")
                return

            if msg == "dave restore me":
                await self.on_member_join(message.author); await message.channel.send("🍊 Roles restored."); return

            if msg == "dave quote":
                await message.channel.send(f"🍊 {random.choice(DAVE_QUOTES)}"); return

            if msg == "dave flipside":
                await message.channel.send("⚠️ Type `CONFIRM` to wipe data."); 
                def check(m): return m.author.id == OWNER_ID and m.content == 'CONFIRM'
                try:
                    await self.wait_for('message', check=check, timeout=10.0)
                    self.db.close(); os.remove(DB_NAME); await self.close(); sys.exit()
                except: await message.channel.send("❌ Cancelled."); return

client = DaveOmega()

# --- 🎲 SECTION 4: SLASH COMMANDS ---
@client.tree.command(name="springlock", description="The suit gamble.")
async def springlock(itn: discord.Interaction):
    if itn.user.id == OWNER_ID and client.safeguard_active:
        return await itn.response.send_message("🎭 The suit jammed. You're too important to die, Sport.")
    if random.randint(1, 10) == 1:
        await itn.response.send_message("💀 **CRUNCH.**"); await itn.user.kick()
    else: await itn.response.send_message("🎭 You survived. +10,000c.")

client.run(TOKEN)