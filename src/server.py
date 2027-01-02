import socket
import threading

from resp import decode_command, encode_command, IncompleteDataError

HOST = "127.0.0.1"
PORT = 6379

def handle_client(client, address):
    buffer = b""
    print(f"* Handling client: {address}")
    try:
        while True:
            received = client.recv(4096)

            if not received:
                break

            buffer += received

            while buffer:
                try:
                    command, consumed = decode_command(buffer)
                except IncompleteDataError:
                    break

                buffer = buffer[consumed:]

                if not command:
                    client.sendall(b"-ERR empty command\r\n")
                    continue



                if command[0].upper() == "PING":
                    response = b"+PONG\r\n"
                elif command[0].upper() == "PONG":
                    response = b"+PING\r\n"
                else:
                    response = b"-ERR unknown command\r\n"

                client.sendall(response)

    except OSError as e:
        print(f"* Client error {address}: {e}")

    finally:
        print(f"* Client disconnected: {address}")


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    print(fr"""
     _ __  _   _ _ __ ___  __| (_)___ 
    | '_ \| | | | '__/ _ \/ _` | / __|
    | |_) | |_| | | |  __/ (_| | \__ \
    | .__/ \__, |_|  \___|\__,_|_|___/
    |_|    |___/     
    pyredis server starting...
    """)
    print(f"* Server listening on {HOST}:{PORT}")
    print("* Protocol: RESP2")
    print("* Mode: Standalone")
    print("* Ready to accept connections")
    print("-" * 45)
    try: 
        while True:
            client, address = server.accept()
            print(f"* Accepted connection from {address}")

            thread = threading.Thread(
                target=handle_client,
                args=(client, address),
                daemon=True
            )

            thread.start()

    except KeyboardInterrupt:
        print("\n* Shutting down pyredis...")

    finally:
        server.close()
        print("* Server closed successfully")

if __name__ == "__main__":
    start_server()
