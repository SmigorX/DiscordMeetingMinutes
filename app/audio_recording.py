import os
from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv()

RECORDINGS_DIR = os.getenv("RECORDINGS_DIR", "/tmp/discord_recordings")
ROBOT_DISCORD_TOKEN = os.getenv("ROBOT_DISCORD_TOKEN")
if not ROBOT_DISCORD_TOKEN:
    raise ValueError("ROBOT_DISCORD_TOKEN is not set in the environment variables.")

async def join_channel(guild_id: int, channel_id: int):
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False # False for testing
            args=[
                "--use-fake-ui-for-media-stream",
                "--allow-file-access-from-files",
            ]
        ) 
        
        page = await browser.new_page()
        
        await page.goto("https://discord.com/login")

        token_js = f'localStorage.setItem("token", \'"{ROBOT_DISCORD_TOKEN}"\');'
        await page.evaluate(token_js)
        print("Token set in localStorage.")

        channel_url = f"https://discord.com/channels/{guild_id}/{channel_id}"
        await page.goto(channel_url)
        await page.wait_for_load_state("networkidle")





