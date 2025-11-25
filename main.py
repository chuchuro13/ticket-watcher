import asyncio
import aiohttp
from bs4 import BeautifulSoup
import time
from flask import Flask
import threading

DISCORD_WEBHOOK = "DISCORD_WEBHOOK_URL"

URL = "https://tixcraft.com/ticket/area/26_sjkh/21215"

KEYWORDS = ["剩", "剩餘", "可售", "立即購買", "購票", "可訂"]

INTERVAL = 40 # 每40秒檢查一次

last_signature = None

async def send_discord(message):
payload = {"content": message}
async with aiohttp.ClientSession() as session:
await session.post(DISCORD_WEBHOOK, json=payload)

async def check_tickets():
global last_signature
headers = {"User-Agent": "Mozilla/5.0 (compatible; TicketWatch/1.0)"}
async with aiohttp.ClientSession() as session:
async with session.get(URL, headers=headers) as resp:
text = await resp.text()
soup = BeautifulSoup(text, "html.parser")
visible_text = soup.get_text(separator=" ", strip=True)

        signature = f"{resp.status}:{len(text)}"
        hit = any(kw in visible_text for kw in KEYWORDS)
        if hit and signature != last_signature:
            last_signature = signature
            msg = f"🎟️ 有票了！！\n網址：{URL}\n時間：{time.strftime('%Y-%m-%d %H:%M:%S')}"
            await send_discord(msg)
            print("【通知已發送】 有票！！！")
        else:
            print("【檢查中】目前還沒票...")

async def main():
print("🚀 Ticket watcher started!")
while True:
try:
await check_tickets()
await asyncio.sleep(INTERVAL)
except Exception as e:
print("Error:", e)

app = Flask(name)

@app.route("/")
def home():
return "Ticket watcher running!"

def flask_thread():
app.run(host="0.0.0.0", port=10000)

if name == "main":
threading.Thread(target=flask_thread).start()
asyncio.run(main())
