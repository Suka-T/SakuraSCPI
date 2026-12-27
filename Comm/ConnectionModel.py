import abc

class CommInterface(abc.ABC):
    @abc.abstractmethod
    def send(self, data):
        pass

    @abc.abstractmethod
    def receive(self) -> str:
        pass

class ConnectionModel(abc.ABC):

    def __init__(self, config):
        self.config = config

    @abc.abstractmethod
    def connect(self) -> CommInterface:
        pass

    @abc.abstractmethod
    def close(self):
        pass

    # With構文対応 
    def __enter__(self):
        return self.connect()

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()