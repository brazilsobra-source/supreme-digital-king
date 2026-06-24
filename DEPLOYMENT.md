# 🚀 সুপ্রিম ডিজিটাল কিং - প্রোডাকশন ডেপ্লয়মেন্ট গাইড

এই গাইডে দেখানো হয়েছে কীভাবে ড্যাশবোর্ড সার্ভারকে ব্যাকগ্রাউন্ডে চালিয়ে রাখতে হয় (অটো-রিস্টার্ট সহ)।

## 1) ডিরেক্টরি সেট

```bash
cd /home/love/Desktop/kali_ai_assistant/digital-king-futuristic
```

## 2) ডিপেন্ডেন্সি ইনস্টল (প্রোজেক্ট লোকাল venv)

```bash
chmod +x setup_universe.sh
./setup_universe.sh
```

> নোট: `setup_universe.sh` React build করে `dashboard/static` প্রস্তুত করে।

## 3) সার্ভার চালান (টেস্ট/স্মোক)

```bash
source venv/bin/activate
python3 dashboard/server.py
```

WebSocket:

- `WS /ws`

HTTP:

- `GET /health`
- `GET /status`

## 4) systemd সার্ভিস সেটআপ (প্রস্তাবিত)

### 4.1 সার্ভিস ফাইল তৈরি করুন

নিচের `supreme-dashboard.service` কনটেন্ট কপি করে `/etc/systemd/system/supreme-dashboard.service` তে বসান।

```ini
[Unit]
Description=Supreme Digital King Dashboard
After=network.target

[Service]
Type=simple
User=love
WorkingDirectory=/home/love/Desktop/kali_ai_assistant/digital-king-futuristic
ExecStart=/home/love/Desktop/kali_ai_assistant/digital-king-futuristic/venv/bin/python3 /home/love/Desktop/kali_ai_assistant/digital-king-futuristic/dashboard/server.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

> `User=love` আপনার ইউজারনেম অনুযায়ী বদলাতে হবে।

### 4.2 enable/start

```bash
sudo systemctl daemon-reload
sudo systemctl enable supreme-dashboard
sudo systemctl start supreme-dashboard
```

### 4.3 স্ট্যাটাস/লগ

```bash
sudo systemctl status supreme-dashboard
sudo journalctl -u supreme-dashboard -f
```

## 5) পোর্ট ব্যস্ত থাকলে

```bash
sudo fuser -k 8765/tcp
```

## 6) Nginx রিভার্স প্রক্সি (ঐচ্ছিক)

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8765;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```
