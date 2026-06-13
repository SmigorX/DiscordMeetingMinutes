import discord
import os
from dotenv import load_dotenv
from discord.ext import bridge

load_dotenv()
intents = discord.Intents.default()
intents.message_content = True
bot = bridge.Bot(command_prefix='$', intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')

@bot.bridge_command(name="join", description="Join the voice channel you are currently in.")
async def join(ctx: discord.ApplicationContext):
    if not ctx.author.voice:
        await ctx.respond("You are not connected to a voice channel.")
        return
    
    if ctx.voice_client is not None:
        await ctx.respond("I am already connected to a voice channel.")
        return
    
    if ctx.voice_client and (ctx.author.voice.channel == ctx.voice_client.channel):
        await ctx.respond("I am already in your voice channel.")
        return

    await ctx.defer() 
    await ctx.author.voice.channel.connect()
    await ctx.respond(f"Joined {ctx.author.voice.channel}!")

@bot.bridge_command(name="leave", description="Leave the voice channel.")
async def leave(ctx: discord.ApplicationContext):
    if not ctx.Guild.voice_client.is_connected():
        await ctx.respond("I am not connected to a voice channel.")
        return

    await ctx.defer()
    await ctx.voice_client.disconnect()
    await ctx.respond("Left the voice channel!")

def on_finished(sink: discord.sinks.WaveSink, ctx: discord.ApplicationContext):
    recording = sink.get_recording()
    filename = f"recording_{ctx.guild.id}_{ctx.channel.id}.wav"
    recording.export(filename, format="wav")
    print(f"Recording saved as {filename}")

@bot.bridge_command(name="record", description="Start recording the voice channel.")
async def record(ctx: discord.ApplicationContext):
    vc = ctx.guild.voice_client

    if vc is None:
        await ctx.respond("I am not connected to a voice channel.")
        return

    if vc.is_recording():
        await ctx.respond("I am already recording.")
        return

    await ctx.defer()
    try:
        await ctx.respond("Starting recording...")
        vc.start_recording(discord.sinks.WaveSink(), on_finished)
        return
    except Exception as e:
        await ctx.respond(f"An error occurred while starting recording: {e}")
        return

if __name__ == "__main__":
    bot.run(os.getenv('DISCORD_TOKEN'))