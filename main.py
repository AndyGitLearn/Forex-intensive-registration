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


HTML_TEMPLATE = """<!DOCTYPE html>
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
        <input id="telegram_username" type="text" placeholder="@username" class="w-full rounded-lg bg-slate-800 border border-slate-700 px-3 py-2 text-sm" />
      </div>
      <div>
        <label class="block text-xs text-slate-400 mb-1">Course Track</label>
        <select id="track" class="w-full rounded-lg bg-slate-800 border border-slate-700 px-3 py-2 text-sm">
          <option value="Basic / Intermediate" data-amount="25000">Basic / Intermediate — 25,000 ETB</option>
          <option value="Advanced" data-amount="50000">Advanced — 50,000 ETB</option>
        </select>
      </div>
      <div>
        <label class="block text-xs text-slate-400 mb-1">TeleBirr Transaction ID (TRX)</label>
        <input id="trx_id" type="text" required placeholder="e.g. TX12345678" class="w-full rounded-lg bg-slate-800 border border-slate-700 px-3 py-2 text-sm" />
      </div>
      <button type="submit" class="w-full bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-semibold py-2.5 rounded-xl text-sm transition">
        Submit Registration
      </button>
    </form>

    <div id="statusMsg" class="text-sm hidden rounded-xl p-3"></div>
  </div>

  <script>
    const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
    if (tg) {
      tg.ready();
      tg.expand();
      const user = tg.initDataUnsafe && tg.initDataUnsafe.user;
      if (user && user.username) {
        document.getElementById("telegram_username").value = "@" + user.username;
      }
    }

    document.getElementById("regForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const selectEl = document.getElementById("track");
      const selectedOpt = selectEl.options[selectEl.selectedIndex];
      const user = tg && tg.initDataUnsafe ? tg.initDataUnsafe.user : null;

      const payload = {
        full_name: document.getElementById("full_name").value.trim(),
        phone: document.getElementById("phone").value.trim(),
        telegram_username: document.getElementById("telegram_username").value.trim(),
        telegram_user_id: user && user.id ? String(user.id) : "",
        track: selectEl.value,
        amount_etb: Number(selectedOpt.getAttribute("data-amount")),
        trx_id: document.getElementById("trx_id").value.trim(),
      };

      const statusBox = document.getElementById("statusMsg");
      statusBox.className = "text-sm rounded-xl p-3 bg-slate-800 text-slate-200";
      statusBox.textContent = "Submitting registration...";
      statusBox.classList.remove("hidden");

      try {
        const res = await fetch("__API_BASE__/register", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Registration failed");
        statusBox.className = "text-sm rounded-xl p-3 bg-emerald-950 border border-emerald-700 text-emerald-200";
        statusBox.textContent = "Submitted! Reference: " + data.reg_id + ". Awaiting payment verification.";
      } catch (err) {
        statusBox.className = "text-sm rounded-xl p-3 bg-rose-950 border border-rose-700 text-rose-200";
        statusBox.textContent = "Error: " + err.message;
      }
    });
  </script>
</body>
</html>
"""


def render_page(base_url: str) -> str:
    return HTML_TEMPLATE.replace("__API_BASE__", base_url or "")


@app.get("/", response_class=HTMLResponse)
async def serve_index(request: Request):
    host = request.headers.get("host", "")
    base_url = APP_URL or (f"https://{host}" if host else "")
    return HTMLResponse(content=render_page(base_url))


@app.post("/register")
async def register_student(payload: RegistrationPayload):
    reg_id = f"FX-{uuid.uuid4().hex[:8].upper()}"
    record = {
        "reg_id": reg_id,
        "full_name": payload.full_name,
        "phone": payload.phone,
        "telegram_username": payload.telegram_username or "",
        "telegram_user_id": payload.telegram_user_id or "",
        "track": payload.track,
        "amount_etb": payload.amount_etb,
        "trx_id": payload.trx_id,
        "status": "PENDING",
    }

    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        if SHEETS_WEBHOOK_URL:
            try:
                resp = await client.post(SHEETS_WEBHOOK_URL, json=record)
                print("Sheets POST status:", resp.status_code, "body:", resp.text[:300])
            except Exception as exc:
                print("Sheets POST error:", repr(exc))
        else:
            print("Sheets POST skipped: SHEETS_WEBHOOK_URL is not set")

        if BOT_TOKEN and ADMIN_CHAT_ID:
            text = (
                f"New Forex Registration ({reg_id})\n"
                f"Name: {payload.full_name}\n"
                f"Phone: {payload.phone}\n"
                f"TG: {payload.telegram_username or 'N/A'} ({payload.telegram_user_id or 'no id'})\n"
                f"Track: {payload.track} ({payload.amount_etb:,} ETB)\n"
                f"TeleBirr TRX: {payload.trx_id}"
            )
            reply_markup = None
            if payload.telegram_user_id:
                reply_markup = {
                    "inline_keyboard": [[
                        {"text": "Approve & Confirm", "callback_data": f"approve:{payload.telegram_user_id}:{reg_id}"},
                        {"text": "Reject", "callback_data": f"reject:{payload.telegram_user_id}:{reg_id}"},
                    ]]
                }
            tg_payload = {"chat_id": ADMIN_CHAT_ID, "text": text}
            if reply_markup:
                tg_payload["reply_markup"] = json.dumps(reply_markup)
            await client.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json=tg_payload)

    return JSONResponse({"ok": True, "reg_id": reg_id})


@app.post("/webhook")
async def telegram_webhook(request: Request):
    update = await request.json()
    if not BOT_TOKEN:
        return JSONResponse({"ok": True})

    host = request.headers.get("host", "")
    app_url = APP_URL or (f"https://{host}" if host else "")

    async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
        if "message" in update:
            msg = update["message"]
            chat_id = msg.get("chat", {}).get("id")
            text = (msg.get("text") or "").strip()
            if chat_id and text.startswith("/start"):
                body = {
                    "chat_id": chat_id,
                    "text": (
                        "Welcome to the Forex Trading Intensive registration bot.\n"
                        "Session: Dec 5, 2026 at 4:00 PM\n"
                        "Venue: Olympia, Gift Real Estate Bldg, 10th Floor, Room No. 1010\n"
                        "Tap below to open the registration form:"
                    ),
                }
                if app_url:
                    body["reply_markup"] = json.dumps({
                        "inline_keyboard": [[{"text": "Open Registration App", "web_app": {"url": app_url}}]]
                    })
                await client.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage", json=body)

        elif "callback_query" in update:
            cq = update["callback_query"]
            cq_id = cq.get("id")
            data = cq.get("data") or ""
            admin_chat = cq.get("message", {}).get("chat", {}).get("id")
            admin_msg_id = cq.get("message", {}).get("message_id")
            parts = data.split(":")
            if len(parts) == 3 and parts[0] in ("approve", "reject"):
                action, student_id, reg_id = parts
                if student_id:
                    student_msg = (
                        f"Your registration ({reg_id}) is CONFIRMED!\n"
                        f"Date & Time: Dec 5, 2026 at 4:00 PM\n"
                        f"Location: Olympia, Gift Real Estate Bldg, 10th Floor, Room No. 1010"
                        if action == "approve"
                        else f"Your registration ({reg_id}) could not be verified. Please contact support with your TeleBirr TRX ID."
                    )
                    await client.post(
                        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                        json={"chat_id": student_id, "text": student_msg},
                    )
                if SHEETS_WEBHOOK_URL:
                    await client.post(
                        SHEETS_WEBHOOK_URL,
                        json={"reg_id": reg_id, "status": "APPROVED" if action == "approve" else "REJECTED"},
                    )
                if admin_chat and admin_msg_id:
                    await client.post(
                        f"https://api.telegram.org/bot{BOT_TOKEN}/editMessageReplyMarkup",
                        json={"chat_id": admin_chat, "message_id": admin_msg_id, "reply_markup": json.dumps({"inline_keyboard": []})},
                    )
                if cq_id:
                    await client.post(
                        f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery",
                        json={"callback_query_id": cq_id, "text": f"Marked as {action.upper()}"},
                    )

    return JSONResponse({"ok": True})
