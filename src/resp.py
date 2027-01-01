"""
resp.py
RESP2 encoder and decoder for pyredis
"""
class IncompleteDataError(Exception):
    """
    Raised when complete RESP message is yet to be arrived.
    """
    pass

def encode_command(command: list[str]) -> bytes:
    """
    Convert a list of string into RESP2 format
    """
    output=f"*{len(command)}\r\n".encode("utf-8")
    
    for val in command:
        encoded_val = val.encode("utf-8")
        output+=f"${len(encoded_val)}\r\n".encode("utf-8")
        output+=encoded_val+b"\r\n"
    
    return output

def decode_command(data: bytes) -> tuple[list[str], int]:
    """
    Decode the RESP2 format into a response to share.
    """
    position = 0

    def read_line() ->bytes:
        nonlocal position
        end = data.find(b"\r\n", position)
        if end == -1:
            raise IncompleteDataError()

        line = data[position:end]
        position = end+2
        return line
    
    #reads array header 
    header = read_line()
    if not header.startswith(b"*"):
        raise ValueError("Excpected RESP2 array")

    try:
        arr_len = int(header[1:])
    except ValueError:
        raise ValueError("Invalid array length")

    if arr_len < 0:
        raise ValueError("Null arrays are not a valid command")

    command = []

    for _ in range(arr_len):
        #reads bulk string length
        header = read_line()

        if not header.startswith(b"$"):
                raise ValueError("Excpected RESP2 bulkstring")

        try:
            bulk_len = int(header[1:])
        except ValueError:
            raise ValueError("Invalid bulk string length")

        if bulk_len < 0:
            raise ValueError("Null bulk strings are not valid command arguments")

        end = position + bulk_len

        if len(data) < end + 2:
            raise IncompleteDataError()

        value = data[position:end]
        position = end

        if data[position:position+2] != b"\r\n":
            raise ValueError("Invalid RESP2 bulk string terminator")

        position += 2
        command.append(value.decode("utf-8"))
    return command, position

def decode_buffer(buffer: bytes) -> tuple[list[list[str]], bytes]:
    """
    Decode all complete commands from a buffer.
    """

    commands = []

    while buffer:
        try:
            command, consumed = decode_command(buffer)
            commands.append(command)
            buffer = buffer[consumed:]

        except IncompleteDataError:
            break

    return commands, buffer

if __name__ == "__main__":
    # Test 1: Normal command
    command = ["SET", "name", "Alice"]
    encoded = encode_command(command)

    decoded, consumed = decode_command(encoded)

    print("Decoded:", decoded)
    assert decoded == command

    # Test 2: Incomplete TCP data
    partial = encoded[:15]

    try:
        decode_command(partial)
    except IncompleteDataError:
        print("Incomplete data detected successfully")

    # Test 3: Multiple commands in one buffer
    command1 = encode_command(["PING"])
    command2 = encode_command(["SET", "name", "Alice"])

    combined = command1 + command2

    commands, remaining = decode_buffer(combined)

    print("Multiple commands:", commands)

    assert commands == [
        ["PING"],
        ["SET", "name", "Alice"]
    ]
    assert remaining == b""
