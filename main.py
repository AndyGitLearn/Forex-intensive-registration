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
  <style>
    body {
      background:
        radial-gradient(circle at top, rgba(16, 185, 129, 0.12), transparent 45%),
        #060911;
    }
  </style>
</head>
<body class="text-slate-100 min-h-screen px-3.5 py-5 flex items-start justify-center">
  <div class="w-full max-w-md bg-slate-900/95 border border-slate-800/90 rounded-2xl p-5 shadow-2xl space-y-5">
    <!-- Header -->
    <div class="space-y-2">
      <div class="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/25 text-emerald-300 text-[11px] font-semibold tracking-wider uppercase">
        <span class="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>
        In-Person Intensive
      </div>
      <h1 class="text-2xl font-bold tracking-tight text-white leading-snug">
        Forex Trading Intensive Registration
      </h1>
      <div class="rounded-xl bg-slate-950/70 border border-slate-800/90 px-3 py-2.5 text-xs text-slate-300 space-y-1">
        <p><span class="text-slate-400">Schedule:</span> <strong class="text-slate-100">Dec 12, 2026 &bull; 4:00 PM</strong></p>
        <p><span class="text-slate-400">Venue:</span> <strong class="text-slate-100">Olympia, Gift Real Estate Bldg, 10th Floor, Room No. 1010</strong></p>
      </div>
    </div>

    <!-- Single-Line Stepper -->
    <div class="grid grid-cols-3 gap-2 text-xs font-semibold">
      <div id="pill-1" class="rounded-xl px-2.5 py-2 text-center whitespace-nowrap bg-emerald-500/15 border border-emerald-400/50 text-emerald-300 transition">
        1. Details
      </div>
      <div id="pill-2" class="rounded-xl px-2.5 py-2 text-center whitespace-nowrap bg-slate-800/60 border border-slate-800 text-slate-400 transition">
        2. Payment
      </div>
      <div id="pill-3" class="rounded-xl px-2.5 py-2 text-center whitespace-nowrap bg-slate-800/60 border border-slate-800 text-slate-400 transition">
        3. Done
      </div>
    </div>

    <!-- STEP 1: DETAILS & TRACK -->
    <section id="step-1" class="space-y-3.5">
      <div>
        <label class="block text-xs font-medium text-slate-200 mb-1.5">
          Full Name <span class="text-rose-400">*</span>
        </label>
        <input id="full_name" type="text" placeholder="Your full name"
          class="w-full rounded-xl bg-slate-950/80 border border-slate-800 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-emerald-400 focus:ring-2 focus:ring-emerald-400/20 transition" />
      </div>

      <div>
        <label class="block text-xs font-medium text-slate-200 mb-1.5">
          Phone Number <span class="text-rose-400">*</span>
        </label>
        <input id="phone" type="tel" placeholder="+2519..."
          class="w-full rounded-xl bg-slate-950/80 border border-slate-800 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-emerald-400 focus:ring-2 focus:ring-emerald-400/20 transition" />
      </div>

      <div>
        <label class="block text-xs font-medium text-slate-200 mb-1.5">
          Telegram Username <span class="text-slate-400 font-normal">(Optional)</span>
        </label>
        <input id="telegram_username" type="text" placeholder="@username"
          class="w-full rounded-xl bg-slate-950/80 border border-slate-800 px-3.5 py-2.5 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-emerald-400 focus:ring-2 focus:ring-emerald-400/20 transition" />
      </div>

      <div>
        <label class="block text-xs font-medium text-slate-200 mb-1.5">
          Course Track <span class="text-rose-400">*</span>
        </label>
        <select id="track"
          class="w-full rounded-xl bg-slate-950/80 border border-slate-800 px-3.5 py-2.5 text-sm text-white focus:outline-none focus:border-emerald-400 focus:ring-2 focus:ring-emerald-400/20 transition">
          <option value="Basic / Intermediate" data-amount="25000">Basic / Intermediate — 25,000 ETB</option>
          <option value="Advanced" data-amount="50000">Advanced — 50,000 ETB</option>
        </select>
      </div>

      <div id="step1Error" class="text-xs text-rose-200 bg-rose-950/70 border border-rose-800/80 rounded-xl px-3.5 py-2.5 hidden"></div>

      <button type="button" id="toStep2Btn"
        class="w-full mt-1 bg-gradient-to-r from-emerald-500 to-emerald-400 hover:from-emerald-400 hover:to-emerald-300 text-slate-950 font-semibold py-3 rounded-xl text-sm shadow-lg shadow-emerald-500/20 transition cursor-pointer">
        Continue to Payment &rarr;
      </button>
    </section>

    <!-- STEP 2: PAYMENT & TRX ID -->
    <section id="step-2" class="space-y-4 hidden">
      <div class="bg-slate-950/80 border border-slate-800 rounded-xl p-4 space-y-2.5 text-sm">
        <div class="flex justify-between items-center gap-2">
          <span class="text-slate-400">Selected Track</span>
          <strong id="summaryTrack" class="text-white text-right"></strong>
        </div>
        <div class="flex justify-between items-center gap-2">
          <span class="text-slate-400">Tuition Fee</span>
          <strong id="summaryAmount" class="text-emerald-400 font-bold text-base"></strong>
        </div>
        <div class="pt-3 border-t border-slate-800/90 flex items-center justify-between gap-3">
          <div>
            <p class="text-[11px] uppercase tracking-wider text-slate-400">TeleBirr &bull; Ephrem Belay</p>
            <p id="telebirrPhone" class="font-mono text-emerald-300 font-semibold text-sm mt-0.5">+251953137052</p>
          </div>
          <button type="button" id="copyPhoneBtn"
            class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-xs font-medium text-slate-100 transition shrink-0 cursor-pointer">
            Copy Number
          </button>
        </div>
      </div>

      <div>
        <label class="block text-xs font-medium text-slate-200 mb-1.5">
          TeleBirr Transaction ID (TRX) <span class="text-rose-400">*</span>
        </label>
        <input id="trx_id" type="text" placeholder="e.g. TX12345678"
          class="w-full rounded-xl bg-slate-950/80 border border-slate-800 px-3.5 py-2.5 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-emerald-400 focus:ring-2 focus:ring-emerald-400/20 transition" />
      </div>

      <div id="step2Error" class="text-xs text-rose-200 bg-rose-950/70 border border-rose-800/80 rounded-xl px-3.5 py-2.5 hidden"></div>

      <div class="flex gap-2.5 pt-1">
        <button type="button" id="backToStep1Btn"
          class="w-1/3 bg-slate-800/90 hover:bg-slate-700 text-slate-200 font-medium py-3 rounded-xl text-sm transition border border-slate-700 cursor-pointer">
          &larr; Back
        </button>
        <button type="button" id="submitRegBtn"
          class="w-2/3 bg-gradient-to-r from-emerald-500 to-emerald-400 hover:from-emerald-400 hover:to-emerald-300 text-slate-950 font-semibold py-3 rounded-xl text-sm shadow-lg shadow-emerald-500/20 transition cursor-pointer">
          Submit Registration
        </button>
      </div>
    </section>

    <!-- STEP 3: CONFIRMATION -->
    <section id="step-3" class="space-y-4 hidden">
      <div class="rounded-xl bg-emerald-950/50 border border-emerald-500/35 p-4 space-y-1.5">
        <p class="text-[11px] uppercase tracking-wider text-emerald-400 font-semibold">Registration Submitted</p>
        <h2 class="text-lg font-bold text-white">Ref: <span id="confRegId" class="font-mono text-emerald-300"></span></h2>
        <p class="text-xs text-emerald-100/85 leading-relaxed">
          Status: <strong>PENDING</strong> — We are verifying your TeleBirr transaction and will notify you here once confirmed.
        </p>
      </div>

      <div class="bg-slate-950/80 border border-slate-800 rounded-xl p-4 text-sm space-y-2">
        <div class="flex justify-between gap-2">
          <span class="text-slate-400">Name</span>
          <strong id="confName" class="text-white text-right"></strong>
        </div>
        <div class="flex justify-between gap-2">
          <span class="text-slate-400">Phone</span>
          <strong id="confPhone" class="text-white text-right"></strong>
        </div>
        <div class="flex justify-between gap-2">
          <span class="text-slate-400">Track</span>
          <strong id="confTrack" class="text-emerald-300 text-right"></strong>
        </div>
        <div class="flex justify-between gap-2">
          <span class="text-slate-400">TRX ID</span>
          <strong id="confTrx" class="font-mono text-white text-right"></strong>
        </div>
        <p class="pt-2.5 border-t border-slate-800/90 text-xs text-slate-300">
          Dec 12, 2026 &bull; 4:00 PM &bull; Olympia, Gift Real Estate Bldg, 10th Floor, Room No. 1010
        </p>
      </div>

      <button type="button" id="newRegBtn"
        class="w-full bg-slate-800/90 hover:bg-slate-700 text-slate-100 font-medium py-3 rounded-xl text-sm transition border border-slate-700 cursor-pointer">
        Register Another Participant
      </button>
    </section>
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

    function setStep(stepNum) {
      [1, 2, 3].forEach((n) => {
        document.getElementById("step-" + n).classList.toggle("hidden", n !== stepNum);
        const pill = document.getElementById("pill-" + n);
        if (n === stepNum) {
          pill.className = "rounded-xl px-2.5 py-2 text-center whitespace-nowrap bg-emerald-500/15 border border-emerald-400/50 text-emerald-300 transition";
        } else if (n < stepNum) {
          pill.className = "rounded-xl px-2.5 py-2 text-center whitespace-nowrap bg-slate-800/90 border border-emerald-700/40 text-emerald-200/80 transition";
        } else {
          pill.className = "rounded-xl px-2.5 py-2 text-center whitespace-nowrap bg-slate-800/60 border border-slate-800 text-slate-400 transition";
        }
      });
    }

    function showError(elId, msg) {
      const el = document.getElementById(elId);
      el.textContent = msg;
      el.classList.remove("hidden");
    }

    function hideError(elId) {
      document.getElementById(elId).classList.add("hidden");
    }

    document.getElementById("toStep2Btn").addEventListener("click", () => {
      hideError("step1Error");
      const fullName = document.getElementById("full_name").value.trim();
      const phone = document.getElementById("phone").value.trim();
      if (!fullName || !phone) {
        showError("step1Error", "Please enter both your Full Name and Phone Number.");
        return;
      }
      const selectEl = document.getElementById("track");
      const selectedOpt = selectEl.options[selectEl.selectedIndex];
      const amount = Number(selectedOpt.getAttribute("data-amount"));

      document.getElementById("summaryTrack").textContent = selectEl.value;
      document.getElementById("summaryAmount").textContent = amount.toLocaleString() + " ETB";
      setStep(2);
    });

    document.getElementById("backToStep1Btn").addEventListener("click", () => {
      hideError("step2Error");
      setStep(1);
    });

    document.getElementById("copyPhoneBtn").addEventListener("click", async (e) => {
      const btn = e.currentTarget;
      try {
        await navigator.clipboard.writeText("+251953137052");
        btn.textContent = "Copied!";
        setTimeout(() => (btn.textContent = "Copy Number"), 1500);
      } catch (_) {
        btn.textContent = "+251953137052";
      }
    });

    document.getElementById("submitRegBtn").addEventListener("click", async () => {
      hideError("step2Error");
      const trxId = document.getElementById("trx_id").value.trim();
      if (!trxId) {
        showError("step2Error", "Please enter your TeleBirr Transaction ID (TRX).");
        return;
      }

      const submitBtn = document.getElementById("submitRegBtn");
      submitBtn.disabled = true;
      submitBtn.textContent = "Submitting...";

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
        trx_id: trxId,
      };

      try {
        const res = await fetch("__API_BASE__/register", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Registration failed");

        document.getElementById("confRegId").textContent = data.reg_id;
        document.getElementById("confName").textContent = payload.full_name;
        document.getElementById("confPhone").textContent = payload.phone;
        document.getElementById("confTrack").textContent = payload.track + " (" + payload.amount_etb.toLocaleString() + " ETB)";
        document.getElementById("confTrx").textContent = payload.trx_id;
        setStep(3);
      } catch (err) {
        showError("step2Error", "Error: " + err.message);
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Submit Registration";
      }
    });

    document.getElementById("newRegBtn").addEventListener("click", () => {
      document.getElementById("full_name").value = "";
      document.getElementById("phone").value = "";
      document.getElementById("trx_id").value = "";
      hideError("step1Error");
      hideError("step2Error");
      setStep(1);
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
                        "Session: Dec 12, 2026 at 4:00 PM\n"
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
                        f"Date & Time: Dec 12, 2026 at 4:00 PM\n"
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
