#tcp_packet_send.py
import socket

HOST = "127.0.0.1"
PORT = 5678
MESSAGE = "ciao"


def main():
    with socket.create_connection((HOST, PORT), timeout=5) as sock:
        sock.sendall(MESSAGE.encode("utf-8"))
        print(f"[+] Inviato '{MESSAGE}' a {HOST}:{PORT}")


if __name__ == "__main__":
    main()