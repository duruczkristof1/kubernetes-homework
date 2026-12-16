import os
import time
import socket
import math
from concurrent.futures import ThreadPoolExecutor
import requests
from flask import Flask, jsonify, request

app = Flask(__name__)
APP_VERSION = os.getenv("APP_VERSION", "1.0")

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for i in range(2, int(math.isqrt(n)) + 1):
        if n % i == 0:
            return False
    return True

@app.route("/api/message", methods=["GET"])
def get_message():
    return jsonify({
        "message": "Hello from Python v2.0!",
        "application": "Kubernetes homework",
        "version": APP_VERSION
    })

@app.route("/api/info", methods=["GET"])
def get_info():
    return jsonify({
        "hostname": socket.gethostname(),
        "version": APP_VERSION
    })

@app.route("/api/compute", methods=["GET"])
def compute():
    try:
        seconds = float(request.args.get("seconds", 5))
    except ValueError:
        seconds = 5.0
    seconds = max(0.1, min(seconds, 15.0))

    start_time = time.time()
    count = 0
    num = 2
    while (time.time() - start_time) < seconds:
        if is_prime(num):
            count += 1
        num += 1

    elapsed = round(time.time() - start_time, 2)
    return jsonify({
        "hostname": socket.gethostname(),
        "execution_time": elapsed,
        "calculation": "prime numbers",
        "result": count
    })

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200

def send_single_request(backend_url: str, duration: int):
    url = f"{backend_url.rstrip('/')}/api/compute?seconds={duration}"
    try:
        resp = requests.get(url, timeout=duration + 5)
        print(f"[OK] {resp.status_code} -> {resp.json()}", flush=True)
    except Exception as e:
        print(f"[ERROR] Request failed: {e}", flush=True)

def run_load_generator():
    backend_url = os.getenv("BACKEND_URL", "http://python-backend:5080")
    interval = float(os.getenv("REQUEST_INTERVAL", "1"))
    duration = int(os.getenv("COMPUTE_DURATION", "5"))
    concurrency = int(os.getenv("CONCURRENT_REQUESTS", "3"))

    print(
        f"Starting load-generator -> target={backend_url}, "
        f"interval={interval}s, duration={duration}s, concurrency={concurrency}",
        flush=True
    )

    with ThreadPoolExecutor(max_workers=max(1, concurrency)) as executor:
        while True:
            futures = [
                executor.submit(send_single_request, backend_url, duration)
                for _ in range(concurrency)
            ]
            for f in futures:
                f.result()
            time.sleep(interval)

if __name__ == "__main__":
    mode = os.getenv("APP_MODE", "server").strip().lower()
    if mode == "load-generator":
        run_load_generator()
    else:
        app.run(host="0.0.0.0", port=5000)
