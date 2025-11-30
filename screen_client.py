import socket
import struct
import cv2
import numpy as np

# ---------------- CONFIG ----------------
SERVER_IP = "192.168.1.100"  # target pc ip address
PORT = 9999
ACCESS_KEY = "bakamederek"  
# ----------------------------------------

def send_access_key(sock: socket.socket, key: str):
    """Send the ACCESS_KEY to the server with 2-byte length prefix."""
    key_bytes = key.encode("utf-8")
    sock.sendall(struct.pack("!H", len(key_bytes)) + key_bytes)

def main():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    print(f"[+] Connecting to server {SERVER_IP}:{PORT}...")
    client_socket.connect((SERVER_IP, PORT))
    print("[+] Connected.")

    # Send ACCESS_KEY for authentication
    send_access_key(client_socket, ACCESS_KEY)
    print("[+] Access key sent.")

    data = b""
    payload_size = struct.calcsize("<Q")  

    try:
        while True:
            # Receive header (frame length)
            while len(data) < payload_size:
                packet = client_socket.recv(4096)
                if not packet:
                    raise ConnectionError("Server disconnected")
                data += packet

            packed_size = data[:payload_size]
            data = data[payload_size:]
            msg_size = struct.unpack("<Q", packed_size)[0]

            # Receive full frame
            while len(data) < msg_size:
                packet = client_socket.recv(4096)
                if not packet:
                    raise ConnectionError("Server disconnected")
                data += packet

            frame_data = data[:msg_size]
            data = data[msg_size:]

            # Decode JPEG bytes to OpenCV image
            frame = np.frombuffer(frame_data, dtype=np.uint8)
            frame = cv2.imdecode(frame, cv2.IMREAD_COLOR)

            # Display
            cv2.imshow("Remote Screen", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                print("[+] Exiting...")
                break

    except ConnectionError as e:
        print(f"[!] {e}")

    finally:
        client_socket.close()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
