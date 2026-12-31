def encode_command(command: list[str]) -> bytes:
    """
    Convert a list of string into RESP2 format
    """
    output=f"*{len(command)}\r\n"
    for val in command:
        encoded_val = val.encode("utf-8")
        output+=f"${len(encoded_val)}\r\n{val}\r\n"
    return output.encode("utf-8")


def decode_command(resp_bytestring: str) -> list:
    """
    Decode the RESP2 format into a response to share.
    """
    data = resp_bytestring
    position = 0
    end = data.index(b"\r\n", position)
    arr_len = int(data[position+1:end])
    position=end+2

    command = []

    return resp_bytestring.decode().split("\r\n")


if __name__ == "__main__":
    command = ["SET", "name", "Alice"]

    encoded = encode_command(command)
    print("Encoded:", encoded)

    decoded = decode_command(encoded)
    print("Decoded:", decoded)

    assert decoded == command