import zmq
import json
import time
import os
import requests


JETSON_IP = input("Input the IP of the Jetson Nano: ")
CLOUD_URL = "https://drowsiness-cloud-803434285389.us-central1.run.app/alert"

context = zmq.Context()
socket = context.socket(zmq.SUB)
socket.connect(f"tcp://{JETSON_IP}:5555")
socket.setsockopt_string(zmq.SUBSCRIBE, "drowsiness")

LOG_FILE = "alert_log.json"

def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            return json.load(f)
    return []

def save_log(log):
    with open(LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)

print(f"[FOG] Listening for alerts from Jetson at {JETSON_IP}...")
print("URL to see Dashboard: https://drowsiness-cloud-803434285389.us-central1.run.app/")

while True:
    try:
        message = socket.recv_string()
        topic, data_str = message.split(" ", 1)
        data = json.loads(data_str)

        print(f"\n[FOG] Alert received!")
        print(f"  Device:    {data['device_id']}")
        print(f"  Time:      {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(data['timestamp']))}")
        print(f"  EAR Value: {data['ear_value']}")

        # Save locally
        log = load_log()
        log.append(data)
        save_log(log)
        print(f"  Saved. Total alerts logged: {len(log)}")

        # Forward to cloud
        try:
            r = requests.post(CLOUD_URL, json=data, timeout=5)
            print(f"  [FOG→CLOUD] Forwarded. Status: {r.status_code}")
        except Exception as e:
            print(f"  [FOG→CLOUD] Failed to forward: {e}")

    except KeyboardInterrupt:
        print("\n[FOG] Shutting down.")
        break