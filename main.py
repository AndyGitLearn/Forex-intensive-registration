import json
import os
import uuid
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
import httpx
from pydantic import BaseModel

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "").strip()
APP_URL = os.getenv("APP_URL", "").strip().rstrip("/")
SHEETS_WEBHOOK_URL = os.getenv("SHEETS_WEBHOOK_URL", "").strip()

app = FastAPI(title="Forex Trading Intensive Registration")


class RegistrationPayload(BaseModel):
    full_name: str
    phone: str
    telegram_username: Optional[str] = ""
    telegram_user_id: Optional[str] = ""
    track: str
    amount_etb: int
    trx_id: str


def render_page(base_url: str) -> str:
    api_base = base_url or ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Forex Trading Intensive — Registration</title>
  <script src="https://telegram.org/js/telegram-web-app.js"></script>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-950 text-slate-100 min-h-screen p-4">
  <div class="max-w-lg mx-auto bg-slate-900 border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
    <div>
      <p class="text-xs uppercase tracking-wider text-emerald-400 font-semibold">In-Person Intensive</p>
      <h1 class="text-xl font-bold mt-1">Forex Trading Intensive Registration</h1>
      <p class="text-sm text-slate-300 mt-1">
        Dec 5, 2026 &bull; 4:00 PM &bull; Olympia, Gift Real Estate Bldg, 10th Floor, Room No. 1010
      </p>
    </div>

    <div class="bg-slate-800/70 rounded-xl p-3 text-sm space-y-1 border border-slate-700/70">
      <p><span class="text-slate-400">Basic / Intermediate:</span> <strong class="text-white">25,000 ETB</strong></p>
      <p><span class="text-slate-400">Advanced:</span> <strong class="text-white">50,000 ETB</strong></p>
      <p><span class="text-slate-400">TeleBirr Payment:</span> <strong class="text-emerald-300">+251953137052 (Ephrem Belay)</strong></p>
    </div>

    <form id="regForm" class="space-y-3">
      <div>
        <label class="block text-xs text-slate-400 mb-1">Full Name</label>
        <input id="full_name" type="text" required class="w-full rounded-lg bg-slate-800 border border-slate-700 px-3 py-2 text-sm" />
      </div>
      <div>
        <label class="block text-xs text-slate-400 mb-1">Phone Number</label>
        <input id="phone" type="tel" required placeholder="+2519..." class="w-full rounded-lg bg-slate-800 border border-slate-700 px-3 py-2 text-sm" />
      </div>
      <div>
        <label class="block text-xs text-slate-400 mb-1">Telegram Username (optional)</label>
        <input id="telegram_username"
