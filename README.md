# zone-near-relay

Webhook relay nhận alert "giá gần zone" từ TradingView (indicator ZoneNear v1) và forward về Telegram. **Tách hoàn toàn khỏi backend DDD — không đụng DB, không ghi signal.**

## 1. Tạo Telegram bot + lấy chat id

1. Mở Telegram, chat với **@BotFather** → `/newbot` → đặt tên → nhận **token** (dạng `123456:ABC...`).
2. Nhắn 1 tin bất kỳ cho bot vừa tạo (hoặc add bot vào group rồi nhắn).
3. Lấy **chat id**: mở `https://api.telegram.org/bot<TOKEN>/getUpdates` → tìm `"chat":{"id": ...}`. Group có id âm (dạng `-100...`).

## 2. Push repo lên GitHub

```bash
cd zone-near-relay
git init
git add .
git commit -m "zone-near-relay init"
git branch -M main
git remote add origin https://github.com/<you>/zone-near-relay.git
git push -u origin main
```

## 3. Deploy trên Render

1. render.com → **New** → **Web Service** → connect GitHub repo.
2. Render tự đọc `render.yaml` (runtime Python, start `gunicorn app:app`).
3. Vào **Environment** set:
   - `TELEGRAM_BOT_TOKEN` = token ở bước 1
   - `TELEGRAM_CHAT_ID`   = chat id ở bước 1
   - `WEBHOOK_SECRET`     = `mralonso` (phải khớp `api_key` trong Pine)
4. Deploy. URL dạng `https://zone-near-relay.onrender.com`.
5. Test: mở URL gốc → thấy `zone-near-relay ok`.

## 4. Gắn webhook vào TradingView

1. Trên chart, indicator **ZoneNear v1** → tạo Alert.
2. Condition: **"Any alert() function call"**.
3. Frequency: **Once Per Bar Close**.
4. Notifications → **Webhook URL**: `https://zone-near-relay.onrender.com/webhook`
5. Message: để trống (Pine đã tự build JSON).

## 5. Test nhanh (không cần đợi tín hiệu)

```bash
curl -X POST https://zone-near-relay.onrender.com/webhook \
  -H "Content-Type: application/json" \
  -d '{"alert_kind":"zone_near","side":"RESISTANCE","symbol":"XAUUSD","price":"4213.20","zone_top":"4228.54","zone_bot":"4225.83","dist":"12.34","tf":"M15","api_key":"mralonso","time_str":"06:30 12/06"}'
```
→ Telegram phải nhận được tin nhắn.

## Lưu ý

- **Render free tier ngủ sau ~15 phút không request** → alert đầu tiên sau khi ngủ có thể trễ 30–60s (cold start). Nếu cần tức thì: ping `/` định kỳ bằng cron-job.org (free), hoặc nâng plan.
- Relay chỉ xử lý `alert_kind == "zone_near"`; mọi payload khác bị bỏ qua (trả 200, không gửi) → an toàn nếu lỡ trỏ nhầm alert khác vào đây.
- Sai `api_key` → trả 401, không gửi.
