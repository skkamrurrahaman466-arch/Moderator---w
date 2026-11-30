# =====================================================================
# MODERATION SERVER AUTO-BUILDER BOT (1-COMMAND ROLES & CHANNELS SETUP)
# Builds a complete Moderation / Appeals / Internal Affairs / Trial HQ
# with Dashed Divider Roles + Pre-Locked Aesthetic Tree Channels!
# Commands: /build_moderation, /build_mod_roles, /build_mod_channels
# Requirements: discord.py, aiohttp | Env Var: BOT_TOKEN
# =====================================================================
import asyncio
import os
import time
import aiohttp
from aiohttp import web
import discord
from discord.ext import commands

TOKEN = os.getenv("BOT_TOKEN", "").strip().strip('"').strip("'")
START_TIME, BOT_STATUS = time.time(), "Starting..."

# Dark-grey color so dashed dividers blend cleanly on Discord dark mode
DIV_COL = 0x2B2D31

# Complete Moderation Server Role Blueprint (Top -> Bottom)
# Format: (RoleName, HexColor, Hoist, TierTag, AdminPerm, ModPerm)
MOD_ROLES = [
    # --- EXECUTIVE & OWNERSHIP ---
    ("-----------Executive Command----------", DIV_COL, False, "div", False, False),
    ("Founder", 0x9B59B6, True, "exec", True, True),
    ("Co-Founder", 0x8E44AD, True, "exec", True, True),
    ("Chief Administrator", 0xE74C3C, True, "exec", True, True),
    ("Head of Moderation", 0xC0392B, True, "exec", True, True),

    # --- INTERNAL AFFAIRS & SECURITY ---
    ("-----------Internal Affairs-----------", DIV_COL, False, "div", False, False),
    ("Director of Internal Affairs", 0xB03A2E, True, "ia", False, True),
    ("Internal Affairs Agent", 0x922B21, True, "ia", False, True),

    # --- ADMINISTRATION ---
    ("------------Administration------------", DIV_COL, False, "div", False, False),
    ("Senior Administrator", 0xE67E22, True, "admin", False, True),
    ("Administrator", 0xF39C12, True, "admin", False, True),
    ("Junior Administrator", 0xF1C40F, True, "admin", False, True),

    # --- MODERATION TEAM ---
    ("-----------Moderation Team-----------", DIV_COL, False, "div", False, False),
    ("Head Moderator", 0x2980B9, True, "mod", False, True),
    ("Senior Moderator", 0x3498DB, True, "mod", False, True),
    ("Full Moderator", 0x5DADE2, True, "mod", False, True),
    ("Appeals Officer", 0x1ABC9C, False, "mod", False, True),

    # --- TRIAL MODERATORS & ACADEMY ---
    ("----------Trial & Academy------------", DIV_COL, False, "div", False, False),
    ("Trial Overseer", 0x16A085, True, "admin", False, True),
    ("Trial Moderator", 0x52BE80, True, "trial", False, False),
    ("Phase 1-3 Trainee", 0x82E0AA, False, "trial", False, False),

    # --- STATUS & UTILITY ---
    ("--------------Status-----------------", DIV_COL, False, "div", False, False),
    ("On-Call Moderator", 0x2ECC71, False, "util", False, False),
    ("On LOA (Excused)", 0x7F8C8D, False, "util", False, False),
    ("Verified Staff", 0x95A5A6, False, "util", False, False),
]

# Pre-Locked Aesthetic Tree-Styled Categories & Channels
# Format: (CategoryName, AccessMode, [(ChannelName, "text"|"voice"), ...])
MOD_CHANNELS = [
    ("✦ ━━〔 📜 MODERATION HQ 〕━━ ✦", "readonly_staff", [
        ("╭・📜・mod-guidelines", "text"),
        ("┃・📢・staff-announcements", "text"),
        ("┃・🎖️・staff-hierarchy", "text"),
        ("┃・⚖️・punishment-matrix", "text"),
        ("╰・🔗・important-links", "text"),
    ]),
    ("✦ ━━〔 🎫 TICKETS & APPEALS 〕━━ ✦", "public_tickets", [
        ("╭・🎫・open-a-ticket", "text"),
        ("┃・⚖️・ban-appeals-info", "text"),
        ("╰・🚨・report-a-player", "text"),
    ]),
    ("✦ ━━〔 🛡️ ACTIVE MODERATION 〕━━ ✦", "all_staff", [
        ("╭・💬・staff-chat", "text"),
        ("┃・🟢・on-call-status", "text"),
        ("┃・📋・shift-handover", "text"),
        ("┃・🏖️・loa-requests", "text"),
        ("╰・🤖・mod-commands", "text"),
        ("🔊 Staff Lounge", "voice"),
        ("🔊 Active Patrol / Watch", "voice"),
    ]),
    ("✦ ━━〔 🎓 TRIAL MOD ACADEMY 〕━━ ✦", "all_staff", [
        ("╭・📖・trial-handbook", "text"),
        ("┃・📝・phase-requests", "text"),
        ("┃・💬・trial-mod-chat", "text"),
        ("╰・📊・phase-evaluations", "text"),
        ("🔊 Trial Training Room", "voice"),
    ]),
    ("✦ ━━〔 ⚔️ FULL MOD & ADMIN DESK 〕━━ ✦", "full_mod", [
        ("╭・⚔️・full-mod-chat", "text"),
        ("┃・📁・case-discussions", "text"),
        ("┃・🚨・escalated-cases", "text"),
        ("╰・🔨・blacklist-database", "text"),
        ("🔊 Hearing Room 1", "voice"),
    ]),
    ("✦ ━━〔 🕵️ INTERNAL AFFAIRS (IA) 〕━━ ✦", "ia_only", [
        ("╭・🕵️・ia-headquarters", "text"),
        ("┃・🚨・staff-reports-ia", "text"),
        ("┃・📁・ia-case-files", "text"),
        ("╰・🔨・staff-strikes-log", "text"),
        ("🔊 Confidential IA Hearing", "voice"),
    ]),
    ("✦ ━━〔 👑 EXECUTIVE & ADMIN HQ 〕━━ ✦", "admin_only", [
        ("╭・👑・executive-chat", "text"),
        ("┃・🗳️・promotions-and-votes", "text"),
        ("╰・🛠️・bot-and-security-cfg", "text"),
        ("🔊 Executive War Room", "voice"),
    ]),
    ("✦ ━━〔 🗄️ LOGS & EVIDENCE VAULT 〕━━ ✦", "logs_only", [
        ("╭・📄・ticket-transcripts", "text"),
        ("┃・⚖️・mod-action-logs", "text"),
        ("┃・🛡️・automod-alerts", "text"),
        ("┃・🗑️・deleted-edited-logs", "text"),
        ("╰・🔍・server-audit-logs", "text"),
    ]),
]


# =====================================================================
# 1. 24/7 KEEP-ALIVE WEB SERVER (RENDER READY)
# =====================================================================
async def run_web():
    """Serves health checks so Render keeps the container alive."""
    app = web.Application()
    fn = lambda r: web.Response(text=f"Moderation Server Builder | Up:{int((time.time()-START_TIME)//60)}m | {BOT_STATUS}")
    app.router.add_get("/", fn)
    app.router.add_get("/health", fn)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", 10000))).start()


async def self_ping():
    await asyncio.sleep(25)
    url = os.environ.get("RENDER_EXTERNAL_URL") or f"http://127.0.0.1:{os.environ.get('PORT', 10000)}/"
    async with aiohttp.ClientSession() as s:
        while True:
            try:
                async with s.get(url, timeout=10):
                    pass
            except Exception:
                pass
            await asyncio.sleep(240)


# =====================================================================
# 2. ROLE & LOCKED CHANNEL BUILDER ENGINE
# =====================================================================
async def create_mod_roles(guild: discord.Guild) -> tuple[dict[str, list[discord.Role]], int]:
    """Creates all Moderation roles + dashed dividers cleanly without duplicates."""
    existing = {r.name: r for r in guild.roles}
    tiers: dict[str, list[discord.Role]] = {}
    created = 0

    for name, hex_col, hoist, tier, is_adm, is_mod in MOD_ROLES:
        role = existing.get(name)
        if not role:
            perms = discord.Permissions.none()
            if is_adm:
                perms = discord.Permissions(administrator=True)
            elif is_mod:
                perms = discord.Permissions(
                    view_audit_log=True,
                    manage_messages=True,
                    kick_members=True,
                    moderate_members=True,
                    manage_nicknames=True,
                    mute_members=True,
                    move_members=True,
                )
            try:
                role = await guild.create_role(
                    name=name,
                    color=discord.Color(hex_col),
                    hoist=hoist,
                    mentionable=(tier != "div"),
                    permissions=perms,
                    reason="Moderation Server Auto-Builder",
                )
                created += 1
                await asyncio.sleep(0.35)
            except Exception as e:
                print(f"Role error ({name}): {e}")
                continue
        tiers.setdefault(tier, []).append(role)

    # Stack roles cleanly in exact Top -> Bottom order under the Bot's highest role
    try:
        top_pos = max(1, guild.me.top_role.position - 1)
        ordered = [r for name, *_ in MOD_ROLES for r in guild.roles if r.name == name]
        positions, cur = {}, top_pos
        for r in ordered:
            if cur >= 1 and r.position < guild.me.top_role.position:
                positions[r] = cur
                cur -= 1
        if positions:
            await guild.edit_role_positions(positions=positions)
    except Exception:
        pass

    return tiers, created


def build_mod_overwrites(guild: discord.Guild, mode: str, tiers: dict[str, list[discord.Role]]) -> dict:
    """Computes strict permission locks for each Moderation Server category."""
    def rf(*keys: str) -> list[discord.Role]:
        return [r for k in keys for r in tiers.get(k, [])]

    ow = {
        guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True, connect=True),
    }
    rw = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, attach_files=True, connect=True, speak=True)
    ro = discord.PermissionOverwrite(view_channel=True, send_messages=False, read_message_history=True)

    # Public ticket / appeal entry channels (read-only for regular users so buttons stay clean)
    if mode == "public_tickets":
        ow[guild.default_role] = ro
        for r in rf("exec", "ia", "admin", "mod"):
            ow[r] = rw
        return ow

    # Everything else is strictly hidden from @everyone
    ow[guild.default_role] = discord.PermissionOverwrite(view_channel=False, connect=False)

    if mode == "readonly_staff":
        for r in rf("mod", "trial", "util"):
            ow[r] = ro
        for r in rf("exec", "ia", "admin"):
            ow[r] = rw
        return ow

    if mode == "logs_only":
        for r in rf("mod", "trial"):
            ow[r] = ro
        for r in rf("exec", "ia", "admin"):
            ow[r] = rw
        return ow

    access_map = {
        "all_staff": ("exec", "ia", "admin", "mod", "trial"),
        "full_mod": ("exec", "ia", "admin", "mod"),
        "ia_only": ("exec", "ia"),
        "admin_only": ("exec", "admin"),
    }
    for r in rf(*access_map.get(mode, ("exec",))):
        ow[r] = rw
    return ow


async def create_mod_channels(guild: discord.Guild, tiers: dict[str, list[discord.Role]]) -> tuple[int, discord.TextChannel | None]:
    """Creates all 8 Moderation categories, text channels & voice hearing rooms."""
    existing_cats = {c.name: c for c in guild.categories}
    created_cnt = 0
    hier_ch = None

    for cat_name, mode, ch_list in MOD_CHANNELS:
        ow = build_mod_overwrites(guild, mode, tiers)
        cat = existing_cats.get(cat_name)
        if not cat:
            try:
                cat = await guild.create_category(name=cat_name, overwrites=ow, reason="Moderation Server Auto-Builder")
                created_cnt += 1
                await asyncio.sleep(0.35)
            except Exception:
                continue

        ex_names = {ch.name for ch in cat.channels}
        for ch_name, ch_type in ch_list:
            if ch_name in ex_names:
                continue
            try:
                if ch_type == "voice":
                    await guild.create_voice_channel(name=ch_name, category=cat, overwrites=ow)
                else:
                    nch = await guild.create_text_channel(name=ch_name, category=cat, overwrites=ow)
                    if "staff-hierarchy" in ch_name:
                        hier_ch = nch
                created_cnt += 1
                await asyncio.sleep(0.35)
            except Exception as e:
                print(f"Channel error ({ch_name}): {e}")

    return created_cnt, hier_ch


# =====================================================================
# 3. BOT CLIENT & SLASH COMMANDS
# =====================================================================
class ModServerBuilderBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents, help_command=None)
        self._synced = False

    async def setup_hook(self):
        if not self._synced:
            try:
                await self.tree.sync()
                self._synced = True
            except Exception as e:
                print(f"Sync notice: {e}")

    async def on_ready(self):
        global BOT_STATUS
        BOT_STATUS = f"ONLINE as {self.user}"
        print(f"✅ Moderation Server Builder Bot ONLINE as {self.user}")
        try:
            await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="/build_moderation 🛡️"))
        except Exception:
            pass


def reg_cmds(bot: ModServerBuilderBot):
    @bot.tree.command(name="build_moderation", description="Auto-build a full Moderation Server (dashed roles + 8 pre-locked categories)!")
    async def s_build(i: discord.Interaction, wipe_existing_channels: bool = False):
        if not i.user.guild_permissions.administrator:
            return await i.response.send_message("❌ Administrators only.", ephemeral=True)
        await i.response.send_message(
            "🛡️ **Building your Moderation Server now...**\n"
            "⏳ Creating **24 roles & dashed dividers** (`Executive`, `Internal Affairs`, `Admin`, `Moderation`, `Trial Academy`) "
            "+ **8 pre-locked categories & voice hearing rooms** (~30s)..."
        )
        g = i.guild
        if wipe_existing_channels:
            for ch in list(g.channels):
                if ch.id != i.channel.id:
                    try:
                        await ch.delete(reason="Moderation Server Fresh Build")
                        await asyncio.sleep(0.3)
                    except Exception:
                        pass

        tiers, r_cnt = await create_mod_roles(g)
        c_cnt, hier_ch = await create_mod_channels(g, tiers)

        # Auto-post a clean Moderation Chain of Command inside #┃・🎖️・staff-hierarchy
        if hier_ch:
            emb = discord.Embed(
                title=f"🛡️ {g.name.upper()} — MODERATION HIERARCHY & ACCESS",
                description=(
                    "**👑 EXECUTIVE COMMAND**\n"
                    "`Founder` ➔ `Co-Founder` ➔ `Chief Administrator` ➔ `Head of Moderation`\n\n"
                    "**🕵️ INTERNAL AFFAIRS (CONFIDENTIAL)**\n"
                    "`Director of Internal Affairs` ➔ `Internal Affairs Agent` *(Handles Staff Reports & Audits)*\n\n"
                    "**⚔️ ADMINISTRATION**\n"
                    "`Senior Administrator` ➔ `Administrator` ➔ `Junior Administrator` ➔ `Trial Overseer`\n\n"
                    "**🛡️ MODERATION TEAM**\n"
                    "`Head Moderator` ➔ `Senior Moderator` ➔ `Full Moderator` • `Appeals Officer`\n\n"
                    "**🎓 TRIAL & ACADEMY**\n"
                    "`Trial Moderator` ➔ `Phase 1-3 Trainee` *(Shadow/Assist only — Full Mod+ claims & closes cases)*"
                ),
                color=discord.Color.from_rgb(220, 53, 69),
            )
            emb.set_footer(text="Follow the Chain of Command • Zero bias, zero unlogged punishments")
            try:
                await hier_ch.send(embed=emb)
            except Exception:
                pass

        await i.channel.send(
            f"✅ **MODERATION SERVER BUILD COMPLETE!**\n"
            f"🎭 **Roles & Dashed Dividers Created:** `{r_cnt}`\n"
            f"📁 **Categories, Text & Voice Channels Created:** `{c_cnt}`\n"
            f"🔒 **Permissions Auto-Locked:** Internal Affairs is hidden from regular Mods, Executive HQ is Admin+ only, and Trial Mods cannot edit Logs!\n"
            f"👉 *Ready to pair with your **Moderation Ticket Bot V2** (`/modticket_setup`) and **Auto-Mod Logger**!*"
        )

    @bot.tree.command(name="build_mod_roles", description="Create ONLY the Moderation roles & dashed dividers")
    async def s_roles(i: discord.Interaction):
        if not i.user.guild_permissions.administrator:
            return await i.response.send_message("❌ Administrators only.", ephemeral=True)
        await i.response.send_message("🎭 Creating all Moderation roles & dashed dividers... (~15s)")
        _, r_cnt = await create_mod_roles(i.guild)
        await i.channel.send(f"✅ Created **`{r_cnt}`** Moderation roles & dashed dividers!")

    @bot.tree.command(name="build_mod_channels", description="Create ONLY the 8 pre-locked Moderation categories & channels")
    async def s_chans(i: discord.Interaction):
        if not i.user.guild_permissions.administrator:
            return await i.response.send_message("❌ Administrators only.", ephemeral=True)
        await i.response.send_message("📁 Creating all 8 pre-locked Moderation categories & channels... (~20s)")
        by_name = {r.name: r for r in i.guild.roles}
        tiers: dict[str, list[discord.Role]] = {}
        for name, _, _, tier, *_ in MOD_ROLES:
            if name in by_name:
                tiers.setdefault(tier, []).append(by_name[name])
        c_cnt, _ = await create_mod_channels(i.guild, tiers)
        await i.channel.send(f"✅ Created **`{c_cnt}`** Moderation categories & channels!")


# =====================================================================
# 4. MAIN ENTRYPOINT (24/7 + 429 AUTO-RETRY)
# =====================================================================
async def main():
    global BOT_STATUS
    await run_web()
    asyncio.create_task(self_ping())
    if not TOKEN:
        BOT_STATUS = "MISSING BOT_TOKEN"
        print("❌ ERROR: Add BOT_TOKEN in Environment Variables!")
        while True:
            await asyncio.sleep(3600)
    w = 90
    while True:
        bot = ModServerBuilderBot()
        reg_cmds(bot)
        try:
            await bot.start(TOKEN)
            break
        except discord.HTTPException as e:
            await bot.close()
            if e.status == 429:
                BOT_STATUS = f"429 wait {w}s"
                await asyncio.sleep(w)
                w = min(w + 60, 300)
            else:
                await asyncio.sleep(60)
        except Exception as e:
            await bot.close()
            BOT_STATUS = f"Retry ({type(e).__name__})"
            await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())
  
