from .ConnectionModel import ConnectionModel, CommInterface
import socket

class SocketCommInterface(CommInterface):
    def __init__(self, sock, buffer_size=4096):
        self.sock = sock
        self.buffer_size = buffer_size

    def send(self, data):
        if isinstance(data, bytes):
            payload = data
        else:
            payload = str(data).encode("utf-8")
        self.sock.sendall(payload)

    def receive(self) -> str:
        data = self.sock.recv(self.buffer_size)
        if not data:
            raise ConnectionError("サーバーが接続を閉じました")
        return data.decode("utf-8")

class SocketConnectionModel(ConnectionModel):
    def __init__(self, config):
        super().__init__(config)
        self.host = config["socket"]["host"]
        self.port = config["socket"]["port"]
        self.timeout = config["socket"]["timeout"]
        self.response_buffer_size = config["socket"]["response_buffer_size"]
        self.sock = None

    def connect(self) -> CommInterface:
        self.sock = socket.create_connection(
            (self.host, self.port), timeout=self.timeout)
        return SocketCommInterface(self.sock, self.response_buffer_size)

    def close(self):
        if self.sock:
            self.sock.close()
            self.sock = None