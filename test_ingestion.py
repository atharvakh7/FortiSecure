import requests
import time
import random

BASE_URL = "http://localhost:5000"

def generate_traffic():
    endpoints = ["/home", "/login", "/dashboard", "/api/data", "/about"]
    methods = ["GET", "POST", "PUT"]
    
    traffic_data = []
    for _ in range(10):
        traffic_data.append({
            "ip_address": f"192.168.1.{random.randint(1, 255)}",
            "endpoint": random.choice(endpoints),
            "method": random.choice(methods),
            "payload_size": random.randint(100, 5000),
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")
        })
    
    return traffic_data

def test_ingestion():
    print("Testing /api/traffic ingestion...")
    data = generate_traffic()
    try:
        response = requests.post(f"{BASE_URL}/api/traffic", json=data)
        if response.status_code == 201:
            print("Success:", response.json())
        else:
            print("Failed:", response.status_code, response.text)
    except Exception as e:
        print(f"Error connecting to server: {e}")

if __name__ == "__main__":
    # Wait for server to start
    time.sleep(2) 
    test_ingestion()
