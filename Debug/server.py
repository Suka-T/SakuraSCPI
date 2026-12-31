
# SCPI Test Server
import socket

DEBUG_HOST = "127.0.0.1"
DEBUG_PORT = 10001
TERMINATOR = "\n"

def process_scpi(command):
    command = command.strip().upper()

    if command == "*IDN?":
        return "TestServer,SCPI-TestDevice,123456,1.0"

    elif command == "*OPC?":
        return "1"

    elif command == "*ESR?":
        return "0"

    elif command == "*STB?":
        return "0"

    elif command == "SYST:ERR?":
        return '0,"No error"'

    elif command == "MEAS:VOLT?":
        return "12.345"

    elif command == "MEAS:CURR?":
        return "0.123"

    elif command == "MEAS:POW?":
        return "1.518"

    elif command == "MEAS:TEMP?":
        return "25.0"

    elif command.endswith("?"):
        return "9999"

    else:
        print("Command executed:", command)
        return None


def main():
    host = DEBUG_HOST
    port = DEBUG_PORT

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen(5)

        print(f"SCPI Test Server started: {host}:{port}", flush=True)

        while True:
            conn, addr = server.accept()

            print("Connected:", addr, flush=True)

            with conn:
                buffer = b""

                while True:
                    data = conn.recv(4096)

                    if not data:
                        print("Disconnected:", addr, flush=True)
                        break

                    buffer += data

                    # SCPIコマンドは改行区切りで処理
                    while TERMINATOR.encode("utf-8") in buffer:
                        raw_command, buffer = buffer.split(TERMINATOR.encode("utf-8"), 1)
                        command = raw_command.decode("utf-8").strip()

                        if not command:
                            continue

                        print("SCPI >>", command, flush=True)

                        response = process_scpi(command)

                        if response is not None:
                            conn.sendall((response + TERMINATOR).encode("utf-8"))
                            print("SCPI <<", response, flush=True)


if __name__ == "__main__":
    main()
