import requests
import time
import random
import sys
import json
from datetime import datetime

BASE_URL = "http://localhost:5000"

def generate_ddos_traffic(target_ip, intensity=100):
    """
    Generates high-volume traffic from a single IP.
    """
    traffic = []
    for _ in range(intensity):
        traffic.append({
            "ip_address": target_ip,
            "endpoint": "/login", # Common target
            "method": "POST",
            "payload_size": random.randint(100, 200),
            "user_agent": "python-requests/2.28", # Bot-like
            "timestamp": datetime.utcnow().isoformat()
        })
    return traffic

def generate_normal_traffic(count=20):
    traffic = []
    endpoints = ["/home", "/about", "/contact", "/products"]
    for _ in range(count):
        traffic.append({
            "ip_address": f"192.168.1.{random.randint(20, 100)}",
            "endpoint": random.choice(endpoints),
            "method": "GET",
            "payload_size": random.randint(500, 2000),
            "user_agent": "Mozilla/5.0 (Windows NT 10.0)",
            "timestamp": datetime.utcnow().isoformat()
        })
    return traffic

def main():
    print("FortiSecure Traffic Replay Engine")
    print("1. Simulate Normal Traffic")
    print("2. Simulate DDoS Attack (UDP Flood style via HTTP)")
    print("3. Simulate Bot Scanning")
    
    # Simple CLI argument or interactive
    mode = "1"
    if len(sys.argv) > 1:
        mode = sys.argv[1]
    
    try:
        while True:
            batch = []
            if mode == "1":
                print("Sending normal traffic batch...")
                batch = generate_normal_traffic(10)
                time.sleep(1)
            elif mode == "2":
                print("Sending ATTACK traffic batch...")
                # Mix of normal and attack
                batch = generate_ddos_traffic("10.0.0.666", intensity=50)
                batch.extend(generate_normal_traffic(5))
                time.sleep(0.5) # Faster
            elif mode == "3":
                print("Sending Bot scan...")
                batch = [{
                    "ip_address": f"1.2.3.{random.randint(1,10)}",
                    "endpoint": "/wp-admin",
                    "method": "GET",
                    "user_agent": "sqlmap/1.4",
                    "timestamp": datetime.utcnow().isoformat()
                }]
                time.sleep(2)
            
            if batch:
                try:
                    resp = requests.post(f"{BASE_URL}/api/traffic", json=batch)
                    print(f"Server: {resp.status_code} - {resp.json().get('message')}")
                    if "attacks_detected" in resp.json() and resp.json()['attacks_detected'] > 0:
                        print(f"!!! ATTACK DETECTED BY SERVER: {resp.json()['attacks_detected']} !!!")
                except Exception as e:
                    print(f"Connection Error: {e}")
                    
    except KeyboardInterrupt:
        print("\nStopping Replay Engine.")

if __name__ == "__main__":
    main()
