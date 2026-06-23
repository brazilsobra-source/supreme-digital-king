#!/usr/bin/env python3
""" 
সুপ্রিম ডিজিটাল কিং - E2E সিস্টেম টেস্ট (WebSocket + পেলোড ভেরিফিকেশন)

নোট: বর্তমান dashboard/server.py JWT ব্যবহার করছে না, তাই token query string ঐচ্ছিক।
"""

import asyncio
import json
import time

import websockets


async def test_websocket() -> None:
    uri = "ws://localhost:8765/ws"
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket সংযোগ সফল")

            # ৫ রাউন্ড ধরে ডেটা আসছে কিনা চেক করুন
            for i in range(5):
                message = await asyncio.wait_for(websocket.recv(), timeout=3.0)
                data = json.loads(message)

                keys = ["bio", "health", "forge", "nova", "temporal", "omni"]
                missing = [k for k in keys if k not in data]

                if missing:
                    print(f"❌ অনুপস্থিত কী: {missing}")
                    return

                year = data.get("temporal", {}).get("currentYear", "N/A")
                dark_flux = data.get("omni", {}).get("matter", {}).get("darkFlux", "N/A")
                print(f"✅ পেলোড সঠিক (রাউন্ড {i+1}) -> year={year}, darkFlux={dark_flux}")

                time.sleep(1)

            print("🎉 সব টেস্ট পাস হয়েছে! সিস্টেম প্রস্তুত।")

    except Exception as e:
        print(f"❌ টেস্ট ব্যর্থ: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(test_websocket())

