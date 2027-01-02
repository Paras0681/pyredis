import socket
from resp import (
    encode_command, 
    decode_response, 
    IncompleteDataError, 
    RespError
)

HOST = "127.0.0.1"
PORT = 6379

def format_response(response):
    """
    Format decoded RESP responses for CLI display.
    """
    if isinstance(response, RespError):
        return f"(error) {response}"
    if response is None:
        return "(nil)"
    if isinstance(response, bytes):
        return response.decode("utf-8", errors="replace")
    if isinstance(response, list):
        if not response:
            return "(empty array)"
        output = []
        for index, item in enumerate(response, start=1):
            output.append(f"{index}) {format_response(item)}")
        return "\n".join(output)
    if isinstance(response, int):
        return f"(integer) {response}"
    return response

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
    
    buffer = b""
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
                while True:
                    try:
                        response, consumed = decode_response(buffer)
                        buffer = buffer[consumed:]
                        print(format_response(response))
                        break
                    except IncompleteDataError:
                        received = client.recv(4096)
                        if not received:
                            print("Connection closed by server.")
                            return
                        buffer += received
            except OSError as e:
                print(f"Connection error: {e}")
                break

            except ValueError as e:
                print(f"Protocol error: {e}")
                break
    except KeyboardInterrupt:
        print("\nExiting pyredis-cli...")

    finally:
        client.close()


if __name__ == "__main__":
    start_client()