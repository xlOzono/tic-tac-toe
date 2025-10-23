import socket

class TicTacToeClient:
    def __init__(self):
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.client_socket.connect(('192.168.100.18', 12345))

    def start(self):
        buf = ""
        while True:
            data = self.client_socket.recv(1024).decode('utf-8')
            if not data:
                break
            buf += data
            print(data, end="")  # Mostrar mensajes/tablero

            if "wins" in data or "draw" in data:
                break

            # Solo pedir jugada cuando el servidor diga “Your move”
            if "Your move" in data:
                move = input().strip()
                self.client_socket.send(move.encode('utf-8'))

if __name__ == "__main__":
    client = TicTacToeClient()
    client.start()