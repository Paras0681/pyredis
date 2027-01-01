import socket
from resp import encode_command

HOST = "127.0.0.1"
PORT = 6379

def start_client():
    print("""
    pyredis-cli 1.0.0
    Connecting to pyredis...
    """)
    try:
        client = socket.create_connection((HOST, PORT))
        print(f"Connected to {HOST}:{PORT}")
    except ConnectionRefusedError:
        print("Could not connect to pyredis server.")
        return

    try:
        while True:
            user_input = input(f"{HOST}:{PORT}> ").strip()
            if not user_input:
                continue
            if user_input.upper() in ("EXIT", "QUIT"):
                break

            command = user_input.split()

            try:
                client.sendall(encode_command(command))
                response = client.recv(4096)

                if not response:
                    print("Connection closed by server.")
                print(response.decode("utf-8").rstrip("\r\n"))

            except OSError as e:
                print(f"Connection error: {e}")
                break
            
    except KeyboardInterrupt:
        print("\nExiting pyredis-cli...")

    finally:
        client.close()


if __name__ == "__main__":
    start_client()