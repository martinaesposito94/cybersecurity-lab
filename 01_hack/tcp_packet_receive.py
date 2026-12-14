import socket

HOST = "127.0.0.1"
PORT = 5678


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen(5)
        print(f"[*] In ascolto su {HOST}:{PORT}...")

        while True:
            conn, addr = server.accept()
            with conn:
                chunks = []
                while True:
                    data = conn.recv(1024)
                    if not data:
                        break
                    chunks.append(data)
                message = b"".join(chunks).decode("utf-8", errors="replace")
                print(f"[+] Ricevuto da {addr}: {message}")


if __name__ == "__main__":
    main()
