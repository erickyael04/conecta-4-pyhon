import numpy as np
import random
import math
import tkinter as tk
from tkinter import messagebox, simpledialog

# --- CONSTANTES ---
ROWS = 6
COLS = 7
PLAYER = 1
AI = 2
EMPTY = 0
WINDOW_LENGTH = 4
CELL_SIZE = 80

# Colores iniciales
COLOR_BG = "#0033a0"  # Azul tablero
COLOR_EMPTY = "white"
COLOR_PLAYER = "red"   # Humano
COLOR_AI = "yellow"    # Robot


# --- FUNCIONES DE JUEGO ---
def create_board():
    return np.zeros((ROWS, COLS), dtype=int)

def drop_piece(board, row, col, piece):
    board[row][col] = piece

def is_valid_location(board, col):
    return board[ROWS - 1][col] == 0

def get_next_open_row(board, col):
    for r in range(ROWS):
        if board[r][col] == 0:
            return r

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


# --- EVALUACIÓN DEL TABLERO ---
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
    # Diagonales
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            window = [board[r+i][c+i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)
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


# --- MINIMAX ---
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


# --- INTERFAZ TKINTER ---
class Connect4App:
    def __init__(self, root):
        self.root = root
        self.root.title("Conecta 4 - Jugador vs Robot 🤖")

        # Colores según elección
        self.choose_colors()

        # Crear tablero
        self.board = create_board()
        self.turn = PLAYER
        self.game_over = False

        # Menú superior
        menubar = tk.Menu(root)
        root.config(menu=menubar)

        game_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Juego", menu=game_menu)
        game_menu.add_command(label="Nuevo juego", command=self.reset_game)
        game_menu.add_command(label="Cambiar colores", command=self.choose_colors)
        game_menu.add_separator()
        game_menu.add_command(label="Salir", command=root.quit)

        # Tablero gráfico
        self.canvas = tk.Canvas(
            root,
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
            bg=COLOR_BG
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.handle_click)
        self.draw_board()

    def choose_colors(self):
        """Permite elegir si el jugador será rojo o amarillo."""
        choice = messagebox.askquestion(
            "Elige tu color 🎨",
            "¿Quieres jugar con las fichas ROJAS?\n(Si eliges 'No', jugarás con AMARILLAS)"
        )
        global COLOR_PLAYER, COLOR_AI
        if choice == "yes":
            COLOR_PLAYER, COLOR_AI = "red", "yellow"
        else:
            COLOR_PLAYER, COLOR_AI = "yellow", "red"
        self.color_player = COLOR_PLAYER
        self.color_ai = COLOR_AI

    def draw_board(self):
        self.canvas.delete("all")
        for r in range(ROWS):
            for c in range(COLS):
                x0 = c * CELL_SIZE + 10
                y0 = (ROWS - 1 - r) * CELL_SIZE + 10
                x1 = x0 + CELL_SIZE - 20
                y1 = y0 + CELL_SIZE - 20

                if self.board[r][c] == PLAYER:
                    color = self.color_player
                elif self.board[r][c] == AI:
                    color = self.color_ai
                else:
                    color = COLOR_EMPTY

                self.canvas.create_oval(x0, y0, x1, y1, fill=color, outline="black", width=2)

    def handle_click(self, event):
        if self.game_over:
            return

        col = event.x // CELL_SIZE
        if col < 0 or col >= COLS:
            return

        if is_valid_location(self.board, col):
            row = get_next_open_row(self.board, col)
            drop_piece(self.board, row, col, PLAYER)
            if winning_move(self.board, PLAYER):
                self.draw_board()
                self.end_game("🎉 ¡Ganaste!", "¡Felicidades! Venciste al robot 🤖")
                return

            self.turn = AI
            self.draw_board()
            self.root.after(700, self.robot_turn)
        else:
            messagebox.showwarning("Columna llena", "Esa columna ya está llena.")

    def robot_turn(self):
        if self.game_over:
            return

        col, _ = minimax(self.board, 4, -math.inf, math.inf, True)
        if col is not None and is_valid_location(self.board, col):
            row = get_next_open_row(self.board, col)
            drop_piece(self.board, row, col, AI)
            if winning_move(self.board, AI):
                self.draw_board()
                self.end_game("😈 El robot gana", "El robot te ha derrotado 🤖")
                return
        self.turn = PLAYER
        self.draw_board()

    def reset_game(self):
        self.board = create_board()
        self.turn = PLAYER
        self.game_over = False
        self.draw_board()

    def end_game(self, title, message):
        self.game_over = True
        messagebox.showinfo(title, message)
        if messagebox.askyesno("¿Jugar otra vez?", "¿Quieres volver a jugar?"):
            self.reset_game()
        else:
            self.root.quit()


# --- MAIN ---
if __name__ == "__main__":
    root = tk.Tk()
    app = Connect4App(root)
    root.mainloop()
