# ============================================================
#  Sha Ali Bot — a general-purpose Discord bot
#  Built with discord.py 2.x
#
#  HOW TO RUN:
#    1. Copy .env.example to a file named .env
#    2. Put your bot token in .env  (DISCORD_TOKEN=.....)
#       NEVER share the token with anyone, and never put it
#       in this file or in a screenshot.
#    3. pip install -r requirements.txt
#    4. python bot.py
#
#  Your bot needs the Privileged Gateway Intents ON in the
#  Discord Developer Portal (Presence, Server Members,
#  Message Content). They are already ON for this bot.
# ============================================================

import asyncio
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import discord
from discord.ext import commands
from dotenv import load_dotenv

# ---------- Load the token from the .env file ----------
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    print("ERROR: DISCORD_TOKEN not set.")
    print("Create a file named .env next to bot.py and add this line:")
    print("    DISCORD_TOKEN=your_bot_token_here")
    print("You can copy .env.example to .env and edit it.")
    sys.exit(1)

# ============================================================
#  CONFIG — change these numbers to match your server
#  (In Discord: Settings > Advanced > turn ON Developer Mode,
#   then right-click a channel > Copy Channel ID.)
#  Use 0 to turn a feature OFF.
# ============================================================
PREFIX = "!"                 # command prefix, e.g. !ping
WELCOME_CHANNEL_ID = 0       # channel for "welcome" messages
GOODBYE_CHANNEL_ID = 0       # channel for "goodbye" messages
LOG_CHANNEL_ID = 0           # channel where joins/leaves/moderation are logged
WARNINGS_FILE = Path(__file__).parent / "warnings.json"

# ============================================================
#  AUTO-REPLIES — small and easy to edit.
#  If a message contains the text on the left, the bot
#  replies with the text on the right. (Lowercase matching.)
# ============================================================
AUTO_REPLIES = {
    "assalamu alaikum": "Walaikum Assalam! 👋 Welcome to the server!",
    "salam": "Walaikum Assalam! 👋",
    "kemon acho": "Alhamdulillah, valo achi! Tumi kemon acho?",
    "kemon aso": "Alhamdulillah, valo achi! Tumi kemon acho?",
    "hello": "Hello! 👋 Type !help to see what I can do.",
    "hi": "Hi there! 👋 Type !help to see what I can do.",
    "thank you": "You're welcome! 😊",
    "thanks": "You're welcome! 😊",
    "shukriya": "You're welcome! 😊",
    "help": "Type !help to see all my commands.",
}

# ============================================================
#  BOT SETUP
# ============================================================
intents = discord.Intents.default()
intents.message_content = True   # needed to read message text
intents.members = True           # needed for welcome / member info
intents.presences = True         # needed for presence info

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=None)


# ---------- Warnings storage (simple JSON file) ----------
def load_warnings():
    """Read warnings from warnings.json (empty if the file is missing)."""
    if WARNINGS_FILE.exists():
        try:
            return json.loads(WARNINGS_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
    return {}


def save_warnings(data):
    """Save warnings to warnings.json."""
    WARNINGS_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


# ---------- Helper: send a log line to the log channel ----------
async def log_action(guild, text):
    """Log a line to LOG_CHANNEL_ID. Does nothing if it is not set."""
    if not LOG_CHANNEL_ID or guild is None:
        return
    try:
        channel = guild.get_channel(LOG_CHANNEL_ID) or bot.get_channel(LOG_CHANNEL_ID)
        if channel is not None:
            await channel.send(f"📋 {text}")
    except discord.DiscordException:
        pass  # logging must never crash the bot


# ---------- Helper: parse "10s", "5m", "2h", "1d" into a time length ----------
def parse_duration(text):
    """Turn '10s' / '5m' / '2h' / '1d' into a timedelta. Returns None if invalid."""
    match = re.fullmatch(r"(\d+)([smhd])", text.strip().lower())
    if not match:
        return None
    amount, unit = int(match.group(1)), match.group(2)
    if unit == "s":
        return timedelta(seconds=amount)
    if unit == "m":
        return timedelta(minutes=amount)
    if unit == "h":
        return timedelta(hours=amount)
    return timedelta(days=amount)


# ============================================================
#  EVENTS — things that happen automatically
# ============================================================
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user} (ID: {bot.user.id})")
    print("Bot is online and ready!")
    # Status text shown under the bot's name in Discord
    await bot.change_presence(
        activity=discord.Game(name=f"{PREFIX}help for commands")
    )


@bot.event
async def on_member_join(member):
    """Welcome a new member when they join the server."""
    if WELCOME_CHANNEL_ID:
        channel = member.guild.get_channel(WELCOME_CHANNEL_ID)
        if channel is not None:
            await channel.send(
                f"👋 Welcome {member.mention} to **{member.guild.name}**! "
                f"You are member #{len(member.guild.members)}. "
                f"Type `{PREFIX}help` to see what I can do."
            )
    await log_action(member.guild, f"➡️ {member} joined the server.")


@bot.event
async def on_member_remove(member):
    """Say goodbye when a member leaves the server."""
    if GOODBYE_CHANNEL_ID:
        channel = member.guild.get_channel(GOODBYE_CHANNEL_ID)
        if channel is not None:
            await channel.send(f"👋 **{member}** left the server. Bye bye!")
    await log_action(member.guild, f"⬅️ {member} left the server.")


@bot.event
async def on_message(message):
    """Auto-replies, then let normal commands run as well."""
    # Never reply to other bots (including ourselves)
    if message.author.bot:
        return

    # Auto-reply: check each trigger (skip messages that are commands)
    if not message.content.startswith(PREFIX):
        text = message.content.lower()
        for trigger, reply in AUTO_REPLIES.items():
            if trigger in text:
                await message.channel.send(reply)
                break

    # Important: without this line, !commands would stop working
    await bot.process_commands(message)


@bot.event
async def on_command_error(ctx, error):
    """Friendly error messages instead of a crash."""
    if isinstance(error, commands.CommandNotFound):
        return  # unknown command — just ignore it
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ You don't have permission to use that command.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Missing something. Try `{PREFIX}help` to see how to use it.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("❌ I couldn't understand that member / number. Check the spelling and try again.")
    elif isinstance(error, commands.BotMissingPermissions):
        await ctx.send("❌ I don't have permission to do that. Check my role permissions.")
    else:
        await ctx.send(f"❌ Something went wrong: {error}")


# ============================================================
#  UTILITY COMMANDS
# ============================================================
@bot.command(name="ping")
async def ping(ctx):
    """Check if the bot is alive + how fast it answers (in ms)."""
    latency = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! {latency}ms")


@bot.command(name="help")
async def help_command(ctx):
    """Show every command the bot has."""
    embed = discord.Embed(
        title="🤖 Sha Ali Bot — Commands",
        description=f"Prefix: `{PREFIX}`  (example: `{PREFIX}ping`)",
        color=discord.Color.blue(),
    )
    embed.add_field(
        name="🛠️ Utility",
        value="`ping` — check the bot is alive\n"
              "`help` — show this list\n"
              "`serverinfo` — info about this server\n"
              "`userinfo [@member]` — info about you or a member",
        inline=False,
    )
    embed.add_field(
        name="🛡️ Moderation (mods only)",
        value="`kick @member [reason]`\n"
              "`ban @member [reason]`\n"
              "`unban <user id or name>`\n"
              "`timeout @member 10m [reason]` (10s / 5m / 2h / 1d)\n"
              "`clear <number>` — delete messages (1–100)\n"
              "`warn @member [reason]` — save a warning\n"
              "`warnings [@member]` — show warnings",
        inline=False,
    )
    embed.add_field(
        name="🎵 Music (join a voice channel first)",
        value="`play <song name or YouTube link>`\n"
              "`queue` — show the song queue\n"
              "`skip` — skip the current song\n"
              "`stop` — stop music and leave voice",
        inline=False,
    )
    embed.add_field(
        name="💬 Auto-replies",
        value="Say `salam`, `hello`, `kemon acho`, `thanks` … and I reply!",
        inline=False,
    )
    await ctx.send(embed=embed)


@bot.command(name="serverinfo")
async def serverinfo(ctx):
    """Show info about this server."""
    guild = ctx.guild
    embed = discord.Embed(title=f"🏠 {guild.name}", color=discord.Color.green())
    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)
    embed.add_field(name="Owner", value=str(guild.owner), inline=True)
    embed.add_field(name="Members", value=str(guild.member_count), inline=True)
    embed.add_field(name="Created", value=guild.created_at.strftime("%d %b %Y"), inline=True)
    embed.add_field(name="Channels", value=str(len(guild.channels)), inline=True)
    embed.add_field(name="Roles", value=str(len(guild.roles)), inline=True)
    embed.add_field(name="Server ID", value=str(guild.id), inline=False)
    await ctx.send(embed=embed)


@bot.command(name="userinfo")
async def userinfo(ctx, member: discord.Member = None):
    """Show info about you, or about the member you mention."""
    member = member or ctx.author  # default: the person who ran the command
    embed = discord.Embed(title=f"👤 {member}", color=discord.Color.purple())
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="Name", value=member.name, inline=True)
    embed.add_field(name="ID", value=str(member.id), inline=True)
    embed.add_field(name="Joined server", value=member.joined_at.strftime("%d %b %Y"), inline=True)
    embed.add_field(name="Account created", value=member.created_at.strftime("%d %b %Y"), inline=True)
    roles = [role.mention for role in member.roles if role.name != "@everyone"]
    embed.add_field(name="Roles", value=", ".join(roles) if roles else "None", inline=False)
    await ctx.send(embed=embed)


# ============================================================
#  MODERATION COMMANDS
# ============================================================
@bot.command(name="kick")
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason="No reason given"):
    """Kick a member out (they can rejoin with a new invite)."""
    await member.kick(reason=reason)
    await ctx.send(f"👢 {member.mention} was kicked. Reason: {reason}")
    await log_action(ctx.guild, f"👢 {ctx.author} kicked {member}. Reason: {reason}")


@bot.command(name="ban")
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason="No reason given"):
    """Ban a member (they cannot come back unless unbanned)."""
    await member.ban(reason=reason)
    await ctx.send(f"🔨 {member.mention} was banned. Reason: {reason}")
    await log_action(ctx.guild, f"🔨 {ctx.author} banned {member}. Reason: {reason}")


@bot.command(name="unban")
@commands.has_permissions(ban_members=True)
async def unban(ctx, *, user):
    """Unban someone by user ID or name (example: !unban 123456789)."""
    banned = [entry async for entry in ctx.guild.bans()]
    for entry in banned:
        # Match by ID or by username
        if str(entry.user.id) == user or entry.user.name.lower() == user.lower():
            await ctx.guild.unban(entry.user)
            await ctx.send(f"✅ {entry.user} was unbanned.")
            await log_action(ctx.guild, f"✅ {ctx.author} unbanned {entry.user}.")
            return
    await ctx.send("❌ I couldn't find that user in the ban list. Use their user ID.")


@bot.command(name="timeout")
@commands.has_permissions(moderate_members=True)
async def timeout(ctx, member: discord.Member, duration, *, reason="No reason given"):
    """Mute a member for a while. Example: !timeout @user 10m spamming"""
    length = parse_duration(duration)
    if length is None:
        await ctx.send("❌ Use a time like `10s`, `5m`, `2h` or `1d`.")
        return
    await member.timeout(length, reason=reason)
    await ctx.send(f"⏰ {member.mention} is timed out for {duration}. Reason: {reason}")
    await log_action(
        ctx.guild, f"⏰ {ctx.author} timed out {member} for {duration}. Reason: {reason}"
    )


@bot.command(name="clear")
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    """Delete the last N messages (1–100). Example: !clear 10"""
    if amount < 1 or amount > 100:
        await ctx.send("❌ Pick a number between 1 and 100.")
        return
    deleted = await ctx.channel.purge(limit=amount + 1)  # +1 to remove the command itself
    await ctx.send(f"🧹 Deleted {len(deleted) - 1} messages.", delete_after=5)
    await log_action(ctx.guild, f"🧹 {ctx.author} cleared {len(deleted) - 1} messages in {ctx.channel.mention}.")


@bot.command(name="warn")
@commands.has_permissions(kick_members=True)
async def warn(ctx, member: discord.Member, *, reason="No reason given"):
    """Warn a member. Warnings are saved in warnings.json."""
    data = load_warnings()
    guild_warns = data.setdefault(str(ctx.guild.id), {})
    user_warns = guild_warns.setdefault(str(member.id), [])
    user_warns.append({
        "reason": reason,
        "moderator": str(ctx.author),
        "time": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    })
    save_warnings(data)
    await ctx.send(
        f"⚠️ {member.mention} was warned ({len(user_warns)} warning(s) total). Reason: {reason}"
    )
    await log_action(ctx.guild, f"⚠️ {ctx.author} warned {member}. Reason: {reason}")


@bot.command(name="warnings")
async def warnings(ctx, member: discord.Member = None):
    """Show warnings for a member (or yourself)."""
    member = member or ctx.author
    data = load_warnings()
    user_warns = data.get(str(ctx.guild.id), {}).get(str(member.id), [])
    if not user_warns:
        await ctx.send(f"✅ {member.mention} has no warnings.")
        return
    lines = [
        f"{i + 1}. {w['reason']} — by {w['moderator']} ({w['time']})"
        for i, w in enumerate(user_warns)
    ]
    await ctx.send(f"⚠️ Warnings for {member.mention} ({len(user_warns)}):\n" + "\n".join(lines))


# ============================================================
#  MUSIC — YouTube audio via yt-dlp, played in voice channels
#  Needs FFmpeg installed on the machine (it already is here).
# ============================================================
import yt_dlp  # noqa: E402  (imported here so the rest of the bot works even if yt-dlp is missing)

YTDL_OPTIONS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "default_search": "ytsearch",   # a plain song name searches YouTube
}
FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",  # no video, audio only
}

ytdl = yt_dlp.YoutubeDL(YTDL_OPTIONS)
music_queues = {}  # one song queue per server: {guild_id: [song, song, ...]}


async def get_song_info(query):
    """Search YouTube (or open a link) and return the first result's info."""
    loop = asyncio.get_running_loop()
    data = await loop.run_in_executor(
        None, lambda: ytdl.extract_info(query, download=False)
    )
    # A search returns a list under "entries"; a direct link returns one video
    if "entries" in data:
        data = data["entries"][0]
    return {"title": data.get("title", "Unknown"), "url": data["url"]}


async def play_next(ctx):
    """Play the next song in this server's queue, if there is one."""
    queue = music_queues.get(ctx.guild.id, [])
    if not queue:
        return
    song = queue.pop(0)
    voice = ctx.voice_client
    if voice is None:
        return

    # Grab the bot's event loop here — the "after" callback below runs
    # in a different thread, so it needs the loop handed to it.
    loop = asyncio.get_running_loop()

    def after_playing(error):
        # When a song ends, play the next one (runs in another thread,
        # so we schedule it back onto the bot's event loop).
        if error:
            print(f"Music player error: {error}")
        asyncio.run_coroutine_threadsafe(play_next(ctx), loop)

    source = discord.FFmpegPCMAudio(song["url"], **FFMPEG_OPTIONS)
    voice.play(source, after=after_playing)
    await ctx.send(f"▶️ Now playing: **{song['title']}** (requested by {song['requester']})")


@bot.command(name="play")
async def play(ctx, *, query):
    """Play a song. Example: !play shape of you  OR  !play <YouTube link>"""
    if ctx.author.voice is None:
        await ctx.send("❌ Join a voice channel first, then use !play.")
        return

    # Join the voice channel (or stay if already there)
    voice = ctx.voice_client
    if voice is None:
        voice = await ctx.author.voice.channel.connect()
    elif voice.channel != ctx.author.voice.channel:
        await voice.move_to(ctx.author.voice.channel)

    await ctx.send(f"🔎 Searching for **{query}**...")
    try:
        song = await get_song_info(query)
    except Exception as e:
        await ctx.send(f"❌ Couldn't find that song: {e}")
        return
    song["requester"] = ctx.author.mention

    queue = music_queues.setdefault(ctx.guild.id, [])
    queue.append(song)
    if not voice.is_playing():
        await play_next(ctx)
    else:
        await ctx.send(f"➕ Added to queue: **{song['title']}** (#{len(queue)} in queue)")


@bot.command(name="queue")
async def show_queue(ctx):
    """Show the songs waiting to play."""
    queue = music_queues.get(ctx.guild.id, [])
    if not queue:
        await ctx.send("📭 The queue is empty. Use `!play <song>` to add one.")
        return
    lines = [f"{i + 1}. {song['title']}" for i, song in enumerate(queue)]
    await ctx.send("🎵 **Queue:**\n" + "\n".join(lines))


@bot.command(name="skip")
async def skip(ctx):
    """Skip the song that is playing now."""
    voice = ctx.voice_client
    if voice is None or not voice.is_playing():
        await ctx.send("❌ Nothing is playing right now.")
        return
    voice.stop()  # the "after" callback automatically starts the next song
    await ctx.send("⏭️ Skipped!")


@bot.command(name="stop")
async def stop(ctx):
    """Stop the music, clear the queue, and leave the voice channel."""
    voice = ctx.voice_client
    music_queues[ctx.guild.id] = []
    if voice is not None:
        await voice.disconnect()
    await ctx.send("⏹️ Stopped the music and left the voice channel.")


# ============================================================
#  START THE BOT
# ============================================================
bot.run(TOKEN)
