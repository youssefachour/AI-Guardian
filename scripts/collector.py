#!/usr/bin/env python3
import time, os, csv, psutil
from datetime import datetime
LOG = os.path.join(os.path.dirname(__file__), "../data/sim_auth.log")  # par défaut on lit le fichier simulé
OUT_CSV = os.path.join(os.path.dirname(__file__), "../data/events.csv")

def tail(path, n=200):
    try:
        with open(path, "r", errors="ignore") as f:
            return f.readlines()[-n:]
    except Exception:
        return []

def parse_auth_lines(lines):
    events = []
    for l in lines:
        l = l.strip()
        if not l:
            continue
        timestamp = datetime.now().isoformat()
        if "sshd" in l or "sudo" in l or "Failed password" in l or "Accepted password" in l:
            events.append({"timestamp": timestamp, "raw": l})
    return events

def get_metrics():
    return {
        "cpu_percent": psutil.cpu_percent(interval=0.1),
        "mem_percent": psutil.virtual_memory().percent,
        "num_procs": len(psutil.pids())
    }

def append_events(events):
    header = ["timestamp","raw","cpu_percent","mem_percent","num_procs"]
    os.makedirs(os.path.join(os.path.dirname(__file__),"../data"), exist_ok=True)
    file_exists = os.path.exists(OUT_CSV)
    with open(OUT_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        if not file_exists:
            writer.writeheader()
        for e in events:
            metrics = get_metrics()
            row = {
                "timestamp": e["timestamp"],
                "raw": e["raw"],
                "cpu_percent": metrics["cpu_percent"],
                "mem_percent": metrics["mem_percent"],
                "num_procs": metrics["num_procs"]
            }
            writer.writerow(row)

def main(poll_seconds=2):
    print("Collector started. Polling every", poll_seconds, "s. Reading:", LOG)
    last_lines = []
    while True:
        lines = tail(LOG, n=500)
        new = [l for l in lines if l not in last_lines]
        if new:
            events = parse_auth_lines(new)
            if events:
                append_events(events)
                print(f"[{datetime.now().isoformat()}] Collected {len(events)} events")
        last_lines = lines
        time.sleep(poll_seconds)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Collector stopped")
