
"""
resp.py
RESP2 encoder and decoder for pyredis
"""

MAX_ARRAY_LENGTH = 1000
MAX_BULK_LENGTH = 1024 * 1024  # 1 MB


class IncompleteDataError(Exception):
    """Raised when complete RESP message is yet to arrive."""
    pass


def encode_command(command: list[str]) -> bytes:
    """Convert a list of strings into RESP2 format."""

    output = f"*{len(command)}\r\n".encode("utf-8")

    for val in command:
        encoded_val = val.encode("utf-8")
        output += f"${len(encoded_val)}\r\n".encode("utf-8")
        output += encoded_val + b"\r\n"

    return output


def decode_command(data: bytes) -> tuple[list[str], int]:
    """Decode a RESP2 command and return the command and bytes consumed."""

    position = 0

    def read_line() -> bytes:
        nonlocal position
        end = data.find(b"\r\n", position)
        if end == -1:
            raise IncompleteDataError()
        line = data[position:end]
        position = end + 2
        return line

    # Read array header
    header = read_line()

    if not header.startswith(b"*"):
        raise ValueError("Expected RESP2 array")

    try:
        arr_len = int(header[1:])
    except ValueError:
        raise ValueError("Invalid array length")

    if arr_len < 0:
        raise ValueError("Null arrays are not valid commands")

    if arr_len > MAX_ARRAY_LENGTH:
        raise ValueError("Array length exceeds maximum limit")

    command = []

    for _ in range(arr_len):

        # Read bulk string header
        header = read_line()

        if not header.startswith(b"$"):
            raise ValueError("Expected RESP2 bulk string")

        try:
            bulk_len = int(header[1:])
        except ValueError:
            raise ValueError("Invalid bulk string length")

        if bulk_len < 0:
            raise ValueError("Null bulk strings are not valid command arguments")

        if bulk_len > MAX_BULK_LENGTH:
            raise ValueError("Bulk string exceeds maximum limit")

        end = position + bulk_len

        if len(data) < end + 2:
            raise IncompleteDataError()

        value = data[position:end]
        position = end

        if data[position:position + 2] != b"\r\n":
            raise ValueError("Invalid RESP2 bulk string terminator")

        position += 2

        try:
            command.append(value.decode("utf-8"))
        except UnicodeDecodeError:
            raise ValueError("Invalid UTF-8 in command argument")

    return command, position


def decode_buffer(buffer: bytes) -> tuple[list[list[str]], bytes]:
    """Decode all complete commands from a buffer."""

    commands = []

    while buffer:
        try:
            command, consumed = decode_command(buffer)
            commands.append(command)
            buffer = buffer[consumed:]

        except IncompleteDataError:
            break

    return commands, buffer

class RespError(Exception):
    """
    Represents a resp error response.
    """
    pass

def decode_response(data: bytes) -> tuple[object, int]:
    """
    Decode a RESP2 response.
    """

    position = 0

    def read_line() -> bytes:
        nonlocal position
        end = data.find(b"\r\n", position)
        if end == -1:
            raise IncompleteDataError()
        line = data[position:end]
        position = end + 2
        return line

    def parse() -> object:
        nonlocal position
        if position >= len(data):
            raise IncompleteDataError()
        # if not data:
        #     raise IncompleteDataError()
        prefix = data[position:position+1]
        position += 1

        # simple str
        if prefix == b"+":
            return read_line().decode("utf-8")
        # err
        elif prefix == b"-":
            return RespError(read_line().decode("utf-8"))
        # int
        elif prefix == b":":
            value = read_line()
            try:
                return int(value)
            except ValueError:
                raise ValueError("Invalid RESP Integer.")
        # bulk str
        elif prefix == b"$":
            try:
                bulk_len = int(read_line())
            except ValueError:
                raise ValueError("Invalid bulk string length.")
            if bulk_len == -1:
                return None
            if bulk_len < -1 or bulk_len > MAX_BULK_LENGTH:
                raise ValueError("Invalid or Excessive bulk string length.")
            end = position + bulk_len
            if len(data) < end + 2:
                raise IncompleteDataError()
            value = data[position:end]
            position = end
            if data[position:position + 2] != b"\r\n":
                raise ValueError("Invalid bulk string terminator")
            position += 2
            return value
        # arr
        elif prefix == b"*":
            try:
                arr_len = int(read_line())
            except ValueError:
                raise ValueError("Invalid array length")

            if arr_len == -1:
                return None

            if arr_len < -1 or arr_len > MAX_ARRAY_LENGTH:
                raise ValueError("Invalid or excessive array length")

            return [parse() for _ in range(arr_len)]

        else:
            raise ValueError(f"Unknown RESP prefix: {prefix!r}")

    response = parse()
    return response, position