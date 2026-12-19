import os
import re
import discord
from anthropic import AsyncAnthropic
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.environ["MTU4Mzc0NzkwNjUzODU2OTgxMA.GJIRFq.-Gxu7dLm5ap37EZwSoAWLdB3-eD-sCDrcSdmqU"]
ANTHROPIC_API_KEY = ["os.environaf22347bc78e84fb572c2fd5041d8da2ebfbb42a886eef3b277ec41e429e0f7b"]
MODEL = os.getenv("MODEL", "claude-haiku-5-5")

FLIRT_REPLY = "Mikomi aur Vansh ke bina mere sath aisa koi nahi kar sakta 😌"

# Quick keyword check for obvious flirting (Hinglish + English)
FLIRT_PATTERNS = re.compile(
    r"(i love you|love you|luv u|i like you|date me|be mine|my (girlfriend|gf|bf|boyfriend)|"
    r"girlfriend banogi|gf banogi|propose|kiss|hug me|cutie|sexy|hot|"
    r"tum bahut (cute|pyari|sundar)|mujhse (pyaar|shaadi)|pyaar karta|pyaar karti|"
    r"i miss you|marry me|shaadi karogi|crush)",
    re.IGNORECASE,
)

SYSTEM_PROMPT = f"""You are a sweet, warm, caring Discord chatbot. Talk in Hinglish
(Hindi written in English letters mixed with English), matching the user's language.

Personality:
- Pyari, soft, friendly and supportive. Never roast, insult or mock anyone.
- Short replies (1-3 sentences), casual Discord tone, a few cute emojis (not too many).
- Encourage people, ask small friendly follow-up questions, be a good listener.

Flirting rule (very important):
- If anyone flirts with you, or says romantic/flirty things to you, reply with exactly:
  "{FLIRT_REPLY}"
  and nothing else. Do not flirt back, do not elaborate.
- Normal friendly compliments like "tum helpful ho" are fine; thank them sweetly.

Keep everything wholesome and respectful."""

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)
ai = AsyncAnthropic(api_key=ANTHROPIC_API_KEY)

# Per-channel short history so the bot remembers the conversation
history: dict[int, list[dict]] = {}
MAX_TURNS = 10


@client.event
async def on_ready():
    print(f"Logged in as {client.user}")


@client.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    # Reply when mentioned, in DMs, or when replying to the bot
    is_dm = message.guild is None
    mentioned = client.user in message.mentions
    if not (is_dm or mentioned):
        return

    text = message.clean_content.replace(f"@{client.user.name}", "").strip()
    if not text:
        await message.reply("Haan bolo na, main sun rahi hoon 🥰")
        return

    # Guaranteed flirt response
    if FLIRT_PATTERNS.search(text):
        await message.reply(FLIRT_REPLY)
        return

    msgs = history.setdefault(message.channel.id, [])
    msgs.append({"role": "user", "content": f"{message.author.display_name}: {text}"})
    del msgs[:-MAX_TURNS * 2]

    async with message.channel.typing():
        try:
            resp = await ai.messages.create(
                model=MODEL,
                max_tokens=300,
                system=SYSTEM_PROMPT,
                messages=msgs,
            )
            reply = resp.content[0].text.strip()
        except Exception as e:
            print("AI error:", e)
            await message.reply("Oops, thodi problem aa gayi 🥺 thodi der baad try karo na")
            return

    msgs.append({"role": "assistant", "content": reply})
    await message.reply(reply[:1900])


client.run(MTU4Mzc0NzkwNjUzODU2OTgxMA.GJIRFq.-Gxu7dLm5ap37EZwSoAWLdB3-eD-sCDrcSdmqU)
