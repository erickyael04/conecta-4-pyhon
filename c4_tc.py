import numpy as np
import random
import math
import tkinter as tk
from tkinter import messagebox, colorchooser

# --------------------
# CONSTANTES / PARÁMETROS
# --------------------
ROWS = 6
COLS = 7
PLAYER = 1
AI = 2
EMPTY = 0
WINDOW_LENGTH = 4

CELL_SIZE = 80
COLOR_BG = "#0033a0"  # fondo del tablero
COLOR_EMPTY = "white"
DEFAULT_PLAYER_COLOR = "red"
DEFAULT_AI_COLOR = "yellow"

# --------------------
# LÓGICA (idéntica a la que pediste)
# --------------------
def create_board():
    board = np.zeros((ROWS, COLS), dtype=int)
    return board

def drop_piece(board, row, col, piece):
    board[row][col] = piece

def is_valid_location(board, col):
    col = int(col)
    return board[ROWS - 1][col] == 0

def get_next_open_row(board, col):
    col = int(col)
    for r in range(ROWS):
        if board[r][col] == 0:
            return r

def print_board(board):
    print(np.flip(board, 0))
    print("  0 1 2 3 4 5 6")

def winning_move(board, piece):
    # Horizontal
    for c in range(COLS - 3):
        for r in range(ROWS):
            if all(board[r][c+i] == piece for i in range(4)):
                return True

    # Vertical
    for c in range(COLS):
        for r in range(ROWS - 3):
            if all(board[r+i][c] == piece for i in range(4)):
                return True

    # Diagonal positiva
    for c in range(COLS - 3):
        for r in range(ROWS - 3):
            if all(board[r+i][c+i] == piece for i in range(4)):
                return True

    # Diagonal negativa
    for c in range(COLS - 3):
        for r in range(3, ROWS):
            if all(board[r-i][c+i] == piece for i in range(4)):
                return True

    return False

# EVALUACIÓN / HEURÍSTICA
def evaluate_window(window, piece):
    score = 0
    opp_piece = PLAYER if piece == AI else AI

    if window.count(piece) == 4:
        score += 100
    elif window.count(piece) == 3 and window.count(EMPTY) == 1:
        score += 5
    elif window.count(piece) == 2 and window.count(EMPTY) == 2:
        score += 2

    if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
        score -= 4

    return score

def score_position(board, piece):
    score = 0

    # Centro
    center_array = [int(i) for i in list(board[:, COLS // 2])]
    center_count = center_array.count(piece)
    score += center_count * 3

    # Horizontal
    for r in range(ROWS):
        row_array = [int(i) for i in list(board[r, :])]
        for c in range(COLS - 3):
            window = row_array[c:c + WINDOW_LENGTH]
            score += evaluate_window(window, piece)

    # Vertical
    for c in range(COLS):
        col_array = [int(i) for i in list(board[:, c])]
        for r in range(ROWS - 3):
            window = col_array[r:r + WINDOW_LENGTH]
            score += evaluate_window(window, piece)

    # Diagonal positiva
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            window = [board[r+i][c+i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)

    # Diagonal negativa
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            window = [board[r+3-i][c+i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)

    return score

def get_valid_locations(board):
    return [c for c in range(COLS) if is_valid_location(board, c)]

def is_terminal_node(board):
    return (winning_move(board, PLAYER) or
            winning_move(board, AI) or
            len(get_valid_locations(board)) == 0)

# MINIMAX con poda alfa-beta (igual que tu referencia)
def minimax(board, depth, alpha, beta, maximizingPlayer):
    valid_locations = get_valid_locations(board)
    terminal = is_terminal_node(board)
    if depth == 0 or terminal:
        if terminal:
            if winning_move(board, AI):
                return (None, 1e6)
            elif winning_move(board, PLAYER):
                return (None, -1e6)
            else:
                return (None, 0)
        else:
            return (None, score_position(board, AI))

    if maximizingPlayer:
        value = -math.inf
        column = random.choice(valid_locations)
        for col in valid_locations:
            row = get_next_open_row(board, col)
            b_copy = board.copy()
            drop_piece(b_copy, row, col, AI)
            new_score = minimax(b_copy, depth-1, alpha, beta, False)[1]
            if new_score > value:
                value = new_score
                column = col
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return column, value
    else:
        value = math.inf
        column = random.choice(valid_locations)
        for col in valid_locations:
            row = get_next_open_row(board, col)
            b_copy = board.copy()
            drop_piece(b_copy, row, col, PLAYER)
            new_score = minimax(b_copy, depth-1, alpha, beta, True)[1]
            if new_score < value:
                value = new_score
                column = col
            beta = min(beta, value)
            if alpha >= beta:
                break
        return column, value

# --------------------
# INTERFAZ TKINTER (GUI)
# --------------------
class Connect4App:
    def __init__(self, root):
        self.root = root
        self.root.title("Conecta 4 - Minimax (IA potente)")

        # colores configurables
        self.player_color = DEFAULT_PLAYER_COLOR
        self.ai_color = DEFAULT_AI_COLOR

        # menú
        menubar = tk.Menu(root)
        root.config(menu=menubar)

        game_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Juego", menu=game_menu)
        game_menu.add_command(label="Nuevo juego", command=self.reset_game)
        game_menu.add_command(label="Elegir color jugador", command=self.choose_player_color)
        game_menu.add_separator()
        game_menu.add_command(label="Salir", command=root.quit)

        # estado del juego
        self.board = create_board()
        self.turn = PLAYER
        self.game_over = False

        # canvas
        self.canvas = tk.Canvas(root, width=COLS*CELL_SIZE, height=ROWS*CELL_SIZE, bg=COLOR_BG)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_click)

        # etiqueta de turno
        self.status_label = tk.Label(root, text="Tu turno", font=("Arial", 12))
        self.status_label.pack(pady=6)

        self.draw_board()

    def draw_board(self):
        self.canvas.delete("all")
        for r in range(ROWS):
            for c in range(COLS):
                x0 = c*CELL_SIZE + 6
                y0 = (ROWS-1-r)*CELL_SIZE + 6
                x1 = x0 + CELL_SIZE - 12
                y1 = y0 + CELL_SIZE - 12
                val = self.board[r][c]
                if val == PLAYER:
                    color = self.player_color
                elif val == AI:
                    color = self.ai_color
                else:
                    color = COLOR_EMPTY
                self.canvas.create_oval(x0, y0, x1, y1, fill=color, outline="black", width=2)
        # columnas numeradas arriba
        for c in range(COLS):
            self.canvas.create_text(c*CELL_SIZE + CELL_SIZE/2, 10, text=str(c), fill="white", font=("Arial", 10, "bold"))

    def on_click(self, event):
        if self.game_over:
            return
        col = event.x // CELL_SIZE
        if col < 0 or col >= COLS:
            return
        if not is_valid_location(self.board, col):
            messagebox.showwarning("Columna llena", "Esa columna está llena.")
            return
        # Jugador
        row = get_next_open_row(self.board, col)
        drop_piece(self.board, row, col, PLAYER)
        self.draw_board()
        if winning_move(self.board, PLAYER):
            self.game_over = True
            self.status_label.config(text="¡Ganaste!")
            messagebox.showinfo("🎉 ¡Ganaste!", "¡Felicidades! Has vencido al robot.")
            self.ask_restart()
            return
        # Turno del AI
        self.turn = AI
        self.status_label.config(text="Turno del robot...")
        # esperar un poco y ejecutar IA para que la UI actualice
        self.root.after(300, self.ai_move)

    def ai_move(self):
        if self.game_over:
            return
        # Usar minimax profundo (puedes ajustar la profundidad; más = más fuerte y lento)
        depth = 5  # lo mismo que en tu referencia (puedes subir a 6 si tu PC lo permite)
        col, score = minimax(self.board.copy(), depth, -math.inf, math.inf, True)
        # seguridad: convertir y validar
        if col is None or int(col) not in get_valid_locations(self.board):
            valid = get_valid_locations(self.board)
            if not valid:
                # empate
                self.game_over = True
                self.status_label.config(text="Empate")
                messagebox.showinfo("Empate", "El tablero está lleno. Empate.")
                self.ask_restart()
                return
            col = random.choice(valid)
        col = int(col)
        row = get_next_open_row(self.board, col)
        drop_piece(self.board, row, col, AI)
        self.draw_board()
        if winning_move(self.board, AI):
            self.game_over = True
            self.status_label.config(text="El robot ganó")
            messagebox.showinfo("😈 El robot gana", "El robot te ha derrotado.")
            self.ask_restart()
            return
        # volver al jugador
        self.turn = PLAYER
        self.status_label.config(text="Tu turno")

    def reset_game(self):
        self.board = create_board()
        self.game_over = False
        self.turn = PLAYER
        self.status_label.config(text="Tu turno")
        self.draw_board()

    def choose_player_color(self):
        # opción simple: elegir entre rojo o amarillo (como pediste)
        choice = messagebox.askquestion("Color", "¿Quieres jugar con fichas ROJAS?\n(Si eliges 'No' jugarás con AMARILLAS)")
        if choice == "yes":
            self.player_color = "red"
            self.ai_color = "yellow"
        else:
            self.player_color = "yellow"
            self.ai_color = "red"
        self.draw_board()

    def ask_restart(self):
        if messagebox.askyesno("Reiniciar", "¿Quieres jugar otra vez?"):
            self.reset_game()
        else:
            # no cerrar automáticamente, pero puedes hacerlo si quieres:
            # self.root.quit()
            self.status_label.config(text="Juego terminado")

# --------------------
# MAIN
# --------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = Connect4App(root)
    root.mainloop()
