def execute_command(command, database):
    if not command:
        return b"-ERR empty command \r\n"
    name = command[0].upper()

    if name == "SET":
        if len(command) != 3:
            return b"- ERR wrong number of argumentgs for 'SET' command\r\n"

        key, value = command[1], command[2]
        database.set(key, value)
        return b"+OK\r\n"
    elif name == "GET":
        if len(command) != 2:
            return b"-ERR wrong number of arguments for 'GET' command\r\n"

        key = command[1]
        value = database.get(key)
        if value is None:
            return b"$-1\r\n"

        encoded = value.encode("utf-8")
        return (f"${len(encoded)}\r\n".encode()+encoded+b"\r\n")
    elif name == "DEL":
        if len(command) <= 2:
            return b"-ERR wrong number of arguments for 'DEL' command\r\n" 
        keys = command[1:]
        value = database.delete(keys)
        return f": {value}\r\n".encode()

    elif name == "EXISTS":
        if len(command) <= 2:
            return b"-ERR wrong number of arguments for 'DEL' command\r\n" 
        keys = command[1:]
        value = database.exists(keys)
        return f": {value}\r\n".encode()
    
    elif name == "PING":
        return b"+PONG\r\n"
    elif name == "PONG":
        return b"+PING\r\n"
    else:
        return b"-ERR unknown command \r\n"