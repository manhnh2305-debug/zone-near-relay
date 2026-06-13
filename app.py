import os
import json
import logging

import requests
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("zone-near-relay")

app = Flask(__name__)

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID   = os.environ.get("TELEGRAM_CHAT_ID", "")
SECRET    = os.environ.get("WEBHOOK_SECRET", "mralonso")  # khớp api_key trong Pine

TG_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"


def send_telegram(text):
    if not BOT_TOKEN or not CHAT_ID:
        log.error("Thiếu TELEGRAM_BOT_TOKEN hoặc TELEGRAM_CHAT_ID")
        return False, "missing telegram env"
    try:
        r = requests.post(
            TG_URL,
            json={
                "chat_id": CHAT_ID,
                "text": text,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=10,
        )
    except Exception as e:  # noqa: BLE001
        log.error("Lỗi gọi Telegram: %s", e)
        return False, str(e)
    if r.status_code != 200:
        log.error("Telegram API %s: %s", r.status_code, r.text)
        return False, r.text
    return True, "ok"


def format_msg(d):
    side   = d.get("side", "")
    is_res = side == "RESISTANCE"
    head   = "\u26a0\ufe0f GI\u00c1 G\u1ea6N KH\u00c1NG C\u1ef0" if is_res else "\U0001f7e2 GI\u00c1 G\u1ea6N H\u1ed6 TR\u1ee2"
    sym    = d.get("symbol", "?")
    tf     = d.get("tf", "")
    price  = d.get("price", "")
    ztop   = d.get("zone_top", "")
    zbot   = d.get("zone_bot", "")
    dist   = d.get("dist", "")
    tstr   = d.get("time_str", "")
    return (
        f"<b>{head}</b>\n"
        f"{sym} \u00b7 {tf}\n"
        f"Gi\u00e1: <b>{price}</b>\n"
        f"Zone: {zbot} \u2013 {ztop}\n"
        f"C\u00e1ch: {dist}\n"
        f"\U0001f550 {tstr}"
    )


@app.route("/", methods=["GET"])
def health():
    return "zone-near-relay ok", 200


@app.route("/webhook", methods=["POST"])
def webhook():
    raw = request.get_data(as_text=True)
    try:
        d = json.loads(raw)
    except Exception as e:  # noqa: BLE001
        log.warning("JSON h\u1ecfng: %s | raw=%s", e, raw[:200])
        return jsonify({"ok": False, "err": "bad json"}), 400

    if d.get("api_key") != SECRET:
        log.warning("api_key sai")
        return jsonify({"ok": False, "err": "unauthorized"}), 401

    # chỉ xử lý alert zone_near, lờ mọi loại khác (an toàn nếu lỡ trỏ nhầm alert)
    if d.get("alert_kind") != "zone_near":
        log.info("B\u1ecf qua alert_kind=%s", d.get("alert_kind"))
        return jsonify({"ok": True, "ignored": True}), 200

    ok, info = send_telegram(format_msg(d))
    return jsonify({"ok": ok, "info": info}), (200 if ok else 502)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
