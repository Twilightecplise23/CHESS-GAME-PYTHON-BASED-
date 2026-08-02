import random

# Piece value scoring
PIECE_VALUES = {'P': 100, 'N': 320, 'B': 330, 'R': 500, 'Q': 900, 'K': 20000}

# Piece-Square Tables (PST) for evaluation
PAWN_TABLE = [
    [ 0,  0,  0,  0,  0,  0,  0,  0],
    [50, 50, 50, 50, 50, 50, 50, 50],
    [10, 10, 20, 30, 30, 20, 10, 10],
    [ 5,  5, 10, 27, 27, 10,  5,  5],
    [ 0,  0,  0, 22, 22,  0,  0,  0],
    [ 5, -5,-10,  0,  0,-10, -5,  5],
    [ 5, 10, 10,-25,-25, 10, 10,  5],
    [ 0,  0,  0,  0,  0,  0,  0,  0]
]

KNIGHT_TABLE = [
    [-50,-40,-30,-30,-30,-30,-40,-50],
    [-40,-20,  0,  0,  0,  0,-20,-40],
    [-30,  0, 10, 15, 15, 10,  0,-30],
    [-30,  5, 15, 20, 20, 15,  5,-30],
    [-30,  0, 15, 20, 20, 15,  0,-30],
    [-30,  5, 10, 15, 15, 10,  5,-30],
    [-40,-20,  0,  5,  5,  0,-20,-40],
    [-50,-40,-30,-30,-30,-30,-40,-50]
]

BISHOP_TABLE = [
    [-20,-10,-10,-10,-10,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5, 10, 10,  5,  0,-10],
    [-10,  5,  5, 10, 10,  5,  5,-10],
    [-10,  0, 10, 10, 10, 10,  0,-10],
    [-10, 10, 10, 10, 10, 10, 10,-10],
    [-10,  5,  0,  0,  0,  0,  5,-10],
    [-20,-10,-10,-10,-10,-10,-10,-20]
]

ROOK_TABLE = [
    [ 0,  0,  0,  0,  0,  0,  0,  0],
    [ 5, 10, 10, 10, 10, 10, 10,  5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [-5,  0,  0,  0,  0,  0,  0, -5],
    [ 0,  0,  0,  5,  5,  0,  0,  0]
]

QUEEN_TABLE = [
    [-20,-10,-10, -5, -5,-10,-10,-20],
    [-10,  0,  0,  0,  0,  0,  0,-10],
    [-10,  0,  5,  5,  5,  5,  0,-10],
    [ -5,  0,  5,  5,  5,  5,  0, -5],
    [  0,  0,  5,  5,  5,  5,  0, -5],
    [-10,  5,  5,  5,  5,  5,  0,-10],
    [-10,  0,  5,  0,  0,  0,  0,-10],
    [-20,-10,-10, -5, -5,-10,-10,-20]
]

PST_MAP = {
    'P': PAWN_TABLE,
    'N': KNIGHT_TABLE,
    'B': BISHOP_TABLE,
    'R': ROOK_TABLE,
    'Q': QUEEN_TABLE
}


class AIBot:
    def __init__(self, difficulty='Medium'):
        self.difficulty = difficulty

    def set_difficulty(self, difficulty):
        self.difficulty = difficulty

    def select_move(self, game_state, valid_moves):
        if not valid_moves:
            return None

        if self.difficulty == 'Easy':
            return random.choice(valid_moves)
        elif self.difficulty == 'Medium':
            depth = 2
            return self.find_best_move(game_state, valid_moves, depth)
        else:  # Hard
            depth = 3
            return self.find_best_move(game_state, valid_moves, depth)

    def find_best_move(self, game_state, valid_moves, depth):
        best_move = None
        max_score = -100000 if game_state.white_to_move else 100000
        alpha = -100000
        beta = 100000

        # Sort moves to optimize alpha-beta pruning (captures first)
        ordered_moves = self._order_moves(valid_moves)

        for move in ordered_moves:
            game_state.make_move(move)
            next_moves = game_state.get_valid_moves()
            score = self._minimax(game_state, next_moves, depth - 1, alpha, beta, not game_state.white_to_move)
            game_state.undo_move()

            if game_state.white_to_move:
                if score > max_score:
                    max_score = score
                    best_move = move
                alpha = max(alpha, max_score)
            else:
                if score < max_score:
                    max_score = score
                    best_move = move
                beta = min(beta, max_score)

            if beta <= alpha:
                break

        return best_move if best_move else random.choice(valid_moves)

    def _minimax(self, game_state, valid_moves, depth, alpha, beta, is_maximizing):
        if depth == 0 or len(valid_moves) == 0:
            return self.evaluate_board(game_state, valid_moves)

        ordered_moves = self._order_moves(valid_moves)

        if is_maximizing:
            max_eval = -100000
            for move in ordered_moves:
                game_state.make_move(move)
                next_moves = game_state.get_valid_moves()
                evaluation = self._minimax(game_state, next_moves, depth - 1, alpha, beta, False)
                game_state.undo_move()
                max_eval = max(max_eval, evaluation)
                alpha = max(alpha, max_eval)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = 100000
            for move in ordered_moves:
                game_state.make_move(move)
                next_moves = game_state.get_valid_moves()
                evaluation = self._minimax(game_state, next_moves, depth - 1, alpha, beta, True)
                game_state.undo_move()
                min_eval = min(min_eval, evaluation)
                beta = min(beta, min_eval)
                if beta <= alpha:
                    break
            return min_eval

    def _order_moves(self, moves):
        # Prefer captures for alpha-beta pruning efficiency
        return sorted(moves, key=lambda m: (1 if m.piece_captured else 0), reverse=True)

    def evaluate_board(self, game_state, valid_moves):
        if len(valid_moves) == 0:
            if game_state.is_in_check():
                return -99999 if game_state.white_to_move else 99999  # Checkmate
            else:
                return 0  # Stalemate

        score = 0
        for r in range(8):
            for c in range(8):
                piece = game_state.board[r][c]
                if piece:
                    color = piece[0]
                    p_type = piece[1]
                    val = PIECE_VALUES.get(p_type, 0)
                    
                    # Position bonus
                    pst_score = 0
                    if p_type in PST_MAP:
                        pst_table = PST_MAP[p_type]
                        row_idx = r if color == 'b' else 7 - r
                        pst_score = pst_table[row_idx][c]

                    total_piece_val = val + pst_score
                    if color == 'w':
                        score += total_piece_val
                    else:
                        score -= total_piece_val

        return score
