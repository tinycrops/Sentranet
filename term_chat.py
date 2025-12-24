# term_chat.py - Run on ANY machine in the Tailnet
import requests
import time
import sys
import threading

# The Hub's Tailscale Address (Hardcoded for Phase 1 simplicity)
HUB_URL = "http://100.76.171.125:8000"
MY_NAME = sys.argv[1] if len(sys.argv) > 1 else "Anon"

last_seen_id = 0

def poll_messages():
    """Background thread to fetch new messages"""
    global last_seen_id
    print(f"--- Connected to Hub as {MY_NAME} ---")
    while True:
        try:
            resp = requests.get(f"{HUB_URL}/stream", params={"since_id": last_seen_id})
            if resp.status_code == 200:
                messages = resp.json()
                for msg in messages:
                    # Clean timestamp
                    ts = time.strftime('%H:%M:%S', time.localtime(msg['timestamp']))
                    print(f"\r[{ts}] {msg['sender']}: {msg['content']}")
                    last_seen_id = max(last_seen_id, msg['id'])
                    # Reprint prompt
                    print(f"> ", end="", flush=True)
            else:
                print("!", end="", flush=True)
        except Exception as e:
            pass
        time.sleep(1)

def main():
    # Verify connection first
    try:
        requests.get(HUB_URL, timeout=2)
    except:
        print(f"❌ Cannot reach Hub at {HUB_URL}. Is Tailscale up?")
        return

    # Start poller
    t = threading.Thread(target=poll_messages, daemon=True)
    t.start()

    # Main loop for sending
    while True:
        try:
            msg = input()
            if msg.strip():
                requests.post(f"{HUB_URL}/send", json={"sender": MY_NAME, "content": msg})
                # We let the poller print our own message so we confirm receipt
        except KeyboardInterrupt:
            print("\nLeaving chat...")
            break

if __name__ == "__main__":
    main()
