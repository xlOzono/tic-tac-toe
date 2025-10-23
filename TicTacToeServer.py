import socket
import threading
import time
from Board import Board


class TicTacToeServer:
    def __init__(self):
        self.board = Board()
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind(('0.0.0.0', 12345))
        self.server_socket.listen(2)
        self.players = []  # [(socket, marker)]
        self.current_player = 0
        self.lock = threading.Lock()

    def send_board_to_all(self):
        state = self.board.display()
        for s, _ in self.players:
            s.send(state.encode('utf-8'))

    def handle_client(self, client_socket, player_idx):
        marker = self.players[player_idx][1]
        client_socket.send(f"You are Player {marker}\n".encode('utf-8'))
        waiting_sent = False
    
        while True:
            # Si NO es tu turno, no bloquees esperando recv()
            if self.current_player != player_idx:
                if not waiting_sent:
                    try:
                        client_socket.send(b"Waiting for opponent...\n")
                        waiting_sent = True
                    except:
                        break
                time.sleep(0.1)
                continue

            # Es tu turno
            
            try:
                waiting_sent = False
                client_socket.send(b"Your move (1-9): ")
                move = client_socket.recv(1024).decode('utf-8').strip()
                if not move:
                    break
            except:
                break

            if move.isdigit() and int(move) in range(1,10):
                pos = int(move) - 1
                with self.lock:
                    if self.board.board[pos] not in ["X","O"]:
                        self.board.update(pos, marker)

                        # AHORA sí: broadcast del tablero actualizado
                        self.send_board_to_all()

                        if self.board.is_winner(marker):
                            for s,_ in self.players:
                                s.send(f"Player {marker} wins!\n".encode('utf-8'))
                            break
                        elif self.board.is_draw():
                            for s,_ in self.players:
                                s.send(b"It's a draw!\n")
                            break
                        else:
                            self.current_player = (self.current_player + 1) % 2
                    else:
                        client_socket.send(b"Invalid move. Try again.\n")
            else:
                client_socket.send(b"Invalid move. Try again.\n")

        client_socket.close()

    def start(self):
        print("Server is waiting for players...")
        while len(self.players) < 2:
            client_socket, address = self.server_socket.accept()
            print(f"Player connected from {address}")
            marker = "X" if len(self.players) == 0 else "O"
            self.players.append((client_socket, marker))

        # Tablero inicial para ambos
        self.send_board_to_all()

        # Lanza hilos por jugador
        for idx, (s, _) in enumerate(self.players):
            threading.Thread(target=self.handle_client, args=(s, idx), daemon=True).start()

        # Mantener vivo el hilo principal
        #for s,_ in self.players:
        #    s.recv(1)
        while True:
            time.sleep(1)

if __name__ == "__main__":
    server = TicTacToeServer()
    server.start()