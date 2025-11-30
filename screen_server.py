
import socket, struct, pickle, sys, time
import smtplib, ssl
from email.mime.text import MIMEText
from datetime import datetime

import mss, numpy as np, cv2

#hano rero nakuyemo email password yajye wakora config kuyawe

# ================== CONFIG ==================
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT_SSL = 465
EMAIL_SENDER = "abayisenga130@gmail.com"         
EMAIL_APP_PASSWORD = "" 
EMAIL_RECEIVER = "abayisengaalbert@gmail.com"  

PORT = 9999
ACCESS_KEY = "bakamederek"  
JPEG_QUALITY = 55                  
TARGET_WIDTH = 1280                
# ============================================

def get_local_ipv4() -> str:
    ip = "127.0.0.1"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
    except Exception:
        try:
            ip = socket.gethostbyname(socket.gethostname())
        except Exception:
            pass
    return ip

def send_ip_email(ip: str):
    try:
        msg = MIMEText(
            f"Screen Server started at {datetime.utcnow().isoformat()}Z\n"
            f"IPv4: {ip}\nPort: {PORT}\n\n"
           
        )
        msg["Subject"] = "Screen Server IP"
        msg["From"] = EMAIL_SENDER
        msg["To"] = EMAIL_RECEIVER

        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT_SSL, context=context) as server:
            server.login(EMAIL_SENDER, EMAIL_APP_PASSWORD)
            server.sendmail(EMAIL_SENDER, [EMAIL_RECEIVER], msg.as_string())
        print(f"[MAIL] Sent IPv4 ({ip}) to {EMAIL_RECEIVER}")
    except Exception as e:
        print("[MAIL] Failed to send IP email:", e)

def accept_with_auth(server_sock: socket.socket) -> socket.socket:
    """
    Accept a client and verify ACCESS_KEY.
    """
    while True:
        conn, addr = server_sock.accept()
        try:
            hdr = conn.recv(2)
            if len(hdr) < 2:
                conn.close()
                continue
            token_len = struct.unpack("!H", hdr)[0]
            token = conn.recv(token_len).decode("utf-8", errors="ignore")
            if token == ACCESS_KEY:
                print(f"[AUTH] OK from {addr}")
                return conn
            else:
                print(f"[AUTH] BAD token from {addr}, closing")
                conn.close()
        except Exception:
            try: conn.close()
            except: pass

def main():
    ip = get_local_ipv4()
    print(f"[INFO] Local IPv4 detected: {ip}:{PORT}")

    # Email the IP 
    send_ip_email(ip)

    # Start TCP server
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((ip, PORT))
    srv.listen(1)
    print(f"[NET] Listening on {ip}:{PORT} ...")

    # Wait for an authenticated client
    conn = accept_with_auth(srv)
    print("[NET] Client connected. Starting capture...")

    # Screen capture loop
    with mss.mss() as sct:
        monitor = sct.monitors[1]  # primary monitor; 
        src_w, src_h = monitor["width"], monitor["height"]

        # compute target size preserving aspect
        scale = TARGET_WIDTH / float(src_w)
        target_w = int(TARGET_WIDTH)
        target_h = int(src_h * scale)

        while True:
            try:
                # Grab BGRA image
                raw = sct.grab(monitor)
                frame = np.array(raw)  # H x W x 4 (BGRA)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

                # Resize to reduce bandwidth
                if src_w != target_w:
                    frame = cv2.resize(frame, (target_w, target_h), interpolation=cv2.INTER_AREA)

                # Encode to JPEG
                ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
                if not ok:
                    continue

                data = buf.tobytes()
                # 8-byte length prefix 
                header = struct.pack("<Q", len(data))
                conn.sendall(header + data)

            except (ConnectionResetError, BrokenPipeError):
                print("[NET] Client disconnected. Waiting for a new client...")
                try: conn.close()
                except: pass
                conn = accept_with_auth(srv)
                print("[NET] Client connected. Resuming capture...")
            except Exception as e:
                print("[ERR] Capture/send error:", e)
                time.sleep(0.05)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
