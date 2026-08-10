import os
import discord
from google import genai

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Geminiクライアントの初期化
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True
discord_client = discord.Client(intents=intents)

@discord_client.event
async def on_ready():
    print(f"Botがログインしました: {discord_client.user}")

@discord_client.event
async def on_message(message):
    if message.author == discord_client.user:
        return

    if discord_client.user.mentioned_in(message) or isinstance(message.channel, discord.DMChannel):
        prompt = message.content.replace(f"<@{discord_client.user.id}>", "").strip()
        
        if not prompt:
            await message.channel.send("何か質問を入力してください！")
            return

        async with message.channel.typing():
            try:
                # 安定版の gemini-1.5-flash を指定
                response = gemini_client.models.generate_content(
                    model='gemini-2.0-flash',
                    contents=prompt
                )
                
                res_text = response.text
                if len(res_text) > 2000:
                    res_text = res_text[:1990] + "..."

                await message.channel.send(res_text)
            except Exception as e:
                await message.channel.send(f"エラーが発生しました: {e}")
                print(f"Error: {e}")

discord_client.run(DISCORD_TOKEN)
