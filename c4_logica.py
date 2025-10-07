import numpy as np
import random
import math


# --- CONSTANTES ---
ROWS = 6
COLS = 7
PLAYER = 1
AI = 2
EMPTY = 0
WINDOW_LENGTH = 4

# --- FUNCIONES BÁSICAS ---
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
    # Imprime el tablero al revés (como en el juego real)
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

# --- EVALUACIÓN ---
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

# --- MINIMAX (inteligencia del robot) ---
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

# --- JUEGO PRINCIPAL ---
def main():
    board = create_board()
    print_board(board)
    game_over = False
    turn = 0  # Humano empieza

    while not game_over:
        if turn == 0:
            # Turno del jugador
            col = int(input("Tu turno (0–6): "))

            if is_valid_location(board, col):
                row = get_next_open_row(board, col)
                drop_piece(board, row, col, PLAYER)

                if winning_move(board, PLAYER):
                    print_board(board)
                    print("🎉 ¡Ganaste!")
                    game_over = True
                else:
                    turn = 1

        else:
            # Turno del robot
            print("🤖 Pensando...")
            col, _ = minimax(board, 5, -math.inf, math.inf, True)
            col = int(col)  # 🔧 Corrección importante

            if is_valid_location(board, col):
                row = get_next_open_row(board, col)
                drop_piece(board, row, col, AI)

                if winning_move(board, AI):
                    print_board(board)
                    print("😈 El robot gana!")
                    game_over = True
                else:
                    turn = 0

        print_board(board)

        if len(get_valid_locations(board)) == 0:
            print("😐 Empate!")
            game_over = True

if __name__ == "__main__":
    main()
