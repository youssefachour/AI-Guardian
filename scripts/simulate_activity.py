#!/usr/bin/env python3
import time, random, os
from datetime import datetime
OUT = os.path.join(os.path.dirname(__file__), "../data/sim_auth.log")
users = ["youssef","root","ubuntu","guest"]
ips = ["192.168.1.10","10.0.0.5","45.33.32.1","8.8.8.8"]

bad_msgs = [
    "Failed password for invalid user admin from {} port 55874 ssh2",
    "Failed password for {} from {} port 22 ssh2",
    "Accepted password for {} from {} port 22 ssh2",
    "pam_unix(sshd:auth): authentication failure; logname= uid=0 euid=0",
    "sudo:     {} : TTY=pts/0 ; PWD=/home/{} ; USER=root ; COMMAND=/bin/cat /etc/shadow"
]

def write_line(msg):
    t = datetime.now().strftime("%b %d %H:%M:%S")
    hostname = "testhost"
    line = f"{t} {hostname} sshd: {msg}\n"
    with open(OUT, "a") as f:
        f.write(line)

if __name__ == "__main__":
    # clear previous file
    try:
        open(OUT, "w").close()
    except:
        pass
    for _ in range(300):
        u = random.choice(users)
        ip = random.choice(ips)
        if random.random() < 0.12:
            msg = random.choice(bad_msgs).format(u, ip)
        else:
            msg = random.choice(bad_msgs[:3]).format(u, ip)
        write_line(msg)
        time.sleep(random.uniform(0.1, 0.6))
    print("Simulation finished:", OUT)
