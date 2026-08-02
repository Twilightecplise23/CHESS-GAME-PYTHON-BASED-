class Move:
    # Ranks and Files mapping
    ranks_to_rows = {"1": 7, "2": 6, "3": 5, "4": 4, "5": 3, "6": 2, "7": 1, "8": 0}
    rows_to_ranks = {v: k for k, v in ranks_to_rows.items()}
    files_to_cols = {"a": 0, "b": 1, "c": 2, "d": 3, "e": 4, "f": 5, "g": 6, "h": 7}
    cols_to_files = {v: k for k, v in files_to_cols.items()}

    def __init__(self, start_sq, end_sq, board, is_en_passant=False, is_castle=False, promotion_choice='Q'):
        self.start_row, self.start_col = start_sq
        self.end_row, self.end_col = end_sq
        self.piece_moved = board[self.start_row][self.start_col]
        self.piece_captured = board[self.end_row][self.end_col]
        
        self.is_pawn_promotion = False
        if self.piece_moved and self.piece_moved[1] == 'P':
            if (self.piece_moved[0] == 'w' and self.end_row == 0) or (self.piece_moved[0] == 'b' and self.end_row == 7):
                self.is_pawn_promotion = True
        
        self.promotion_choice = promotion_choice
        self.is_en_passant = is_en_passant
        if self.is_en_passant:
            self.piece_captured = 'bP' if self.piece_moved[0] == 'w' else 'wP'

        self.is_castle = is_castle
        self.move_id = self.start_row * 1000 + self.start_col * 100 + self.end_row * 10 + self.end_col

    def __eq__(self, other):
        if isinstance(other, Move):
            return self.move_id == other.move_id
        return False

    def get_chess_notation(self, all_legal_moves=None):
        if self.is_castle:
            return "O-O" if self.end_col == 6 else "O-O-O"

        piece_type = self.piece_moved[1]
        start_file = self.cols_to_files[self.start_col]
        end_file = self.cols_to_files[self.end_col]
        end_rank = self.rows_to_ranks[self.end_row]
        dest_sq = f"{end_file}{end_rank}"

        if piece_type == 'P':
            if self.piece_captured:
                notation = f"{start_file}x{dest_sq}"
            else:
                notation = dest_sq
            if self.is_pawn_promotion:
                notation += f"={self.promotion_choice}"
            return notation

        capture_str = "x" if self.piece_captured else ""
        return f"{piece_type}{capture_str}{dest_sq}"


class CastleRights:
    def __init__(self, wks, wqs, bks, bqs):
        self.wks = wks
        self.wqs = wqs
        self.bks = bks
        self.bqs = bqs


class GameState:
    def __init__(self):
        # 8x8 Board representation
        self.board = [
            ["bR", "bN", "bB", "bQ", "bK", "bB", "bN", "bR"],
            ["bP", "bP", "bP", "bP", "bP", "bP", "bP", "bP"],
            [None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, None],
            [None, None, None, None, None, None, None, None],
            ["wP", "wP", "wP", "wP", "wP", "wP", "wP", "wP"],
            ["wR", "wN", "wB", "wQ", "wK", "wB", "wN", "wR"]
        ]
        self.white_to_move = True
        self.move_log = []
        self.white_king_location = (7, 4)
        self.black_king_location = (0, 4)

        self.in_check = False
        self.pins = []
        self.checks = []

        self.en_passant_possible = None  # Coordinates (row, col)
        self.en_passant_log = [self.en_passant_possible]

        self.current_castle_rights = CastleRights(True, True, True, True)
        self.castle_rights_log = [CastleRights(self.current_castle_rights.wks,
                                               self.current_castle_rights.wqs,
                                               self.current_castle_rights.bks,
                                               self.current_castle_rights.bqs)]
        self.captured_pieces = {'w': [], 'b': []}

    def make_move(self, move):
        self.board[move.start_row][move.start_col] = None
        
        # Handle pawn promotion
        if move.is_pawn_promotion:
            self.board[move.end_row][move.end_col] = move.piece_moved[0] + move.promotion_choice
        else:
            self.board[move.end_row][move.end_col] = move.piece_moved

        # Handle captured piece
        if move.piece_captured:
            self.captured_pieces[move.piece_moved[0]].append(move.piece_captured)

        # Handle En Passant capture
        if move.is_en_passant:
            pawn_row = move.start_row
            self.board[pawn_row][move.end_col] = None

        # Update En Passant possible target
        if move.piece_moved[1] == 'P' and abs(move.start_row - move.end_row) == 2:
            self.en_passant_possible = ((move.start_row + move.end_row) // 2, move.start_col)
        else:
            self.en_passant_possible = None
        self.en_passant_log.append(self.en_passant_possible)

        # Handle Castling move
        if move.is_castle:
            if move.end_col - move.start_col == 2:  # Kingside
                self.board[move.end_row][5] = self.board[move.end_row][7]
                self.board[move.end_row][7] = None
            else:  # Queenside
                self.board[move.end_row][3] = self.board[move.end_row][0]
                self.board[move.end_row][0] = None

        # Update King location
        if move.piece_moved == 'wK':
            self.white_king_location = (move.end_row, move.end_col)
        elif move.piece_moved == 'bK':
            self.black_king_location = (move.end_row, move.end_col)

        # Update Castling Rights
        self.update_castle_rights(move)
        self.castle_rights_log.append(CastleRights(self.current_castle_rights.wks,
                                                   self.current_castle_rights.wqs,
                                                   self.current_castle_rights.bks,
                                                   self.current_castle_rights.bqs))

        self.move_log.append(move)
        self.white_to_move = not self.white_to_move

    def undo_move(self):
        if len(self.move_log) == 0:
            return None

        move = self.move_log.pop()
        self.board[move.start_row][move.start_col] = move.piece_moved
        self.board[move.end_row][move.end_col] = move.piece_captured if not move.is_en_passant else None

        if move.piece_captured and not move.is_en_passant:
            if move.piece_moved[0] in self.captured_pieces and self.captured_pieces[move.piece_moved[0]]:
                self.captured_pieces[move.piece_moved[0]].pop()

        # Undo En Passant
        if move.is_en_passant:
            self.board[move.end_row][move.end_col] = None
            pawn_row = move.start_row
            captured_pawn = 'bP' if move.piece_moved[0] == 'w' else 'wP'
            self.board[pawn_row][move.end_col] = captured_pawn
            if move.piece_moved[0] in self.captured_pieces and self.captured_pieces[move.piece_moved[0]]:
                self.captured_pieces[move.piece_moved[0]].pop()

        self.en_passant_log.pop()
        self.en_passant_possible = self.en_passant_log[-1]

        # Undo Castling Rights
        self.castle_rights_log.pop()
        new_rights = self.castle_rights_log[-1]
        self.current_castle_rights = CastleRights(new_rights.wks, new_rights.wqs, new_rights.bks, new_rights.bqs)

        # Undo Castle Rook positions
        if move.is_castle:
            if move.end_col - move.start_col == 2:  # Kingside
                self.board[move.end_row][7] = self.board[move.end_row][5]
                self.board[move.end_row][5] = None
            else:  # Queenside
                self.board[move.end_row][0] = self.board[move.end_row][3]
                self.board[move.end_row][3] = None

        # Update King locations
        if move.piece_moved == 'wK':
            self.white_king_location = (move.start_row, move.start_col)
        elif move.piece_moved == 'bK':
            self.black_king_location = (move.start_row, move.start_col)

        self.white_to_move = not self.white_to_move
        return move

    def update_castle_rights(self, move):
        if move.piece_moved == 'wK':
            self.current_castle_rights.wks = False
            self.current_castle_rights.wqs = False
        elif move.piece_moved == 'bK':
            self.current_castle_rights.bks = False
            self.current_castle_rights.bqs = False
        elif move.piece_moved == 'wR':
            if move.start_row == 7:
                if move.start_col == 0:
                    self.current_castle_rights.wqs = False
                elif move.start_col == 7:
                    self.current_castle_rights.wks = False
        elif move.piece_moved == 'bR':
            if move.start_row == 0:
                if move.start_col == 0:
                    self.current_castle_rights.bqs = False
                elif move.start_col == 7:
                    self.current_castle_rights.bks = False

        # If a rook is captured on its home square
        if move.piece_captured == 'wR':
            if move.end_row == 7:
                if move.end_col == 0:
                    self.current_castle_rights.wqs = False
                elif move.end_col == 7:
                    self.current_castle_rights.wks = False
        elif move.piece_captured == 'bR':
            if move.end_row == 0:
                if move.end_col == 0:
                    self.current_castle_rights.bqs = False
                elif move.end_col == 7:
                    self.current_castle_rights.bks = False

    def get_valid_moves(self):
        moves = []
        self.in_check, self.pins, self.checks = self.check_for_pins_and_checks()
        king_row, king_col = self.white_king_location if self.white_to_move else self.black_king_location

        if self.in_check:
            if len(self.checks) == 1:  # Single check: block or capture checking piece, or move king
                moves = self.get_all_possible_moves()
                check = self.checks[0]
                check_row, check_col = check[0], check[1]
                checking_piece = self.board[check_row][check_col]
                valid_squares = []

                if checking_piece[1] == 'N':
                    valid_squares = [(check_row, check_col)]
                else:
                    for i in range(1, 8):
                        valid_sq = (king_row + check[2] * i, king_col + check[3] * i)
                        valid_squares.append(valid_sq)
                        if valid_sq[0] == check_row and valid_sq[1] == check_col:
                            break

                # Remove moves that don't block check or move king
                for i in range(len(moves) - 1, -1, -1):
                    if moves[i].piece_moved[1] != 'K':
                        if not (moves[i].end_row, moves[i].end_col) in valid_squares:
                            moves.pop(i)
            else:  # Double check: king MUST move
                self.get_king_moves(king_row, king_col, moves)
        else:  # Not in check
            moves = self.get_all_possible_moves()
            self.get_castle_moves(king_row, king_col, moves)

        return moves

    def is_in_check(self):
        in_check, _, _ = self.check_for_pins_and_checks()
        return in_check

    def check_for_pins_and_checks(self):
        pins = []
        checks = []
        in_check = False
        
        if self.white_to_move:
            enemy_color = "b"
            ally_color = "w"
            start_row, start_col = self.white_king_location
        else:
            enemy_color = "w"
            ally_color = "b"
            start_row, start_col = self.black_king_location

        directions = ((-1, 0), (0, -1), (1, 0), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1))
        for j, d in enumerate(directions):
            possible_pin = ()
            for i in range(1, 8):
                end_row = start_row + d[0] * i
                end_col = start_col + d[1] * i
                if 0 <= end_row < 8 and 0 <= end_col < 8:
                    end_piece = self.board[end_row][end_col]
                    if end_piece is not None and end_piece[0] == ally_color and end_piece[1] != 'K':
                        if possible_pin == ():
                            possible_pin = (end_row, end_col, d[0], d[1])
                        else:
                            break
                    elif end_piece is not None and end_piece[0] == enemy_color:
                        piece_type = end_piece[1]
                        # Check if piece can attack along direction d
                        is_orthogonal = (0 <= j <= 3)
                        is_diagonal = (4 <= j <= 7)
                        
                        if (is_orthogonal and piece_type == 'R') or \
                           (is_diagonal and piece_type == 'B') or \
                           (i == 1 and piece_type == 'P' and ((enemy_color == 'w' and 4 <= j <= 5) or (enemy_color == 'b' and 6 <= j <= 7))) or \
                           (piece_type == 'Q') or \
                           (i == 1 and piece_type == 'K'):
                            if possible_pin == ():
                                in_check = True
                                checks.append((end_row, end_col, d[0], d[1]))
                                break
                            else:
                                pins.append(possible_pin)
                                break
                        else:
                            break
                else:
                    break

        # Check for Knight attacks
        knight_moves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
        for m in knight_moves:
            end_row = start_row + m[0]
            end_col = start_col + m[1]
            if 0 <= end_row < 8 and 0 <= end_col < 8:
                end_piece = self.board[end_row][end_col]
                if end_piece is not None and end_piece[0] == enemy_color and end_piece[1] == 'N':
                    in_check = True
                    checks.append((end_row, end_col, m[0], m[1]))

        return in_check, pins, checks

    def get_all_possible_moves(self):
        moves = []
        for r in range(8):
            for c in range(8):
                turn = self.board[r][c][0] if self.board[r][c] else None
                if (turn == 'w' and self.white_to_move) or (turn == 'b' and not self.white_to_move):
                    piece = self.board[r][c][1]
                    if piece == 'P':
                        self.get_pawn_moves(r, c, moves)
                    elif piece == 'R':
                        self.get_rook_moves(r, c, moves)
                    elif piece == 'N':
                        self.get_knight_moves(r, c, moves)
                    elif piece == 'B':
                        self.get_bishop_moves(r, c, moves)
                    elif piece == 'Q':
                        self.get_queen_moves(r, c, moves)
                    elif piece == 'K':
                        self.get_king_moves(r, c, moves)
        return moves

    def get_pawn_moves(self, r, c, moves):
        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
                self.pins.pop(i)
                break

        if self.white_to_move:
            move_amount = -1
            start_row = 6
            enemy_color = 'b'
        else:
            move_amount = 1
            start_row = 1
            enemy_color = 'w'

        # Advance 1 square
        if self.board[r + move_amount][c] is None:
            if not piece_pinned or pin_direction == (move_amount, 0):
                moves.append(Move((r, c), (r + move_amount, c), self.board))
                # Advance 2 squares
                if r == start_row and self.board[r + 2 * move_amount][c] is None:
                    moves.append(Move((r, c), (r + 2 * move_amount, c), self.board))

        # Captures
        for dc in [-1, 1]:
            if 0 <= c + dc < 8:
                if not piece_pinned or pin_direction == (move_amount, dc):
                    target = self.board[r + move_amount][c + dc]
                    if target is not None and target[0] == enemy_color:
                        moves.append(Move((r, c), (r + move_amount, c + dc), self.board))
                    elif (r + move_amount, c + dc) == self.en_passant_possible:
                        moves.append(Move((r, c), (r + move_amount, c + dc), self.board, is_en_passant=True))

    def get_rook_moves(self, r, c, moves):
        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
                if self.board[r][c][1] != 'Q':
                    self.pins.pop(i)
                break

        directions = ((-1, 0), (0, -1), (1, 0), (0, 1))
        enemy_color = "b" if self.white_to_move else "w"
        for d in directions:
            if not piece_pinned or pin_direction == d or pin_direction == (-d[0], -d[1]):
                for i in range(1, 8):
                    end_row = r + d[0] * i
                    end_col = c + d[1] * i
                    if 0 <= end_row < 8 and 0 <= end_col < 8:
                        end_piece = self.board[end_row][end_col]
                        if end_piece is None:
                            moves.append(Move((r, c), (end_row, end_col), self.board))
                        elif end_piece[0] == enemy_color:
                            moves.append(Move((r, c), (end_row, end_col), self.board))
                            break
                        else:
                            break
                    else:
                        break

    def get_knight_moves(self, r, c, moves):
        piece_pinned = False
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piece_pinned = True
                self.pins.pop(i)
                break

        if piece_pinned:
            return  # Pinned knight can never move

        knight_moves = ((-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1))
        ally_color = "w" if self.white_to_move else "b"
        for m in knight_moves:
            end_row = r + m[0]
            end_col = c + m[1]
            if 0 <= end_row < 8 and 0 <= end_col < 8:
                end_piece = self.board[end_row][end_col]
                if end_piece is None or end_piece[0] != ally_color:
                    moves.append(Move((r, c), (end_row, end_col), self.board))

    def get_bishop_moves(self, r, c, moves):
        piece_pinned = False
        pin_direction = ()
        for i in range(len(self.pins) - 1, -1, -1):
            if self.pins[i][0] == r and self.pins[i][1] == c:
                piece_pinned = True
                pin_direction = (self.pins[i][2], self.pins[i][3])
                self.pins.pop(i)
                break

        directions = ((-1, -1), (-1, 1), (1, -1), (1, 1))
        enemy_color = "b" if self.white_to_move else "w"
        for d in directions:
            if not piece_pinned or pin_direction == d or pin_direction == (-d[0], -d[1]):
                for i in range(1, 8):
                    end_row = r + d[0] * i
                    end_col = c + d[1] * i
                    if 0 <= end_row < 8 and 0 <= end_col < 8:
                        end_piece = self.board[end_row][end_col]
                        if end_piece is None:
                            moves.append(Move((r, c), (end_row, end_col), self.board))
                        elif end_piece[0] == enemy_color:
                            moves.append(Move((r, c), (end_row, end_col), self.board))
                            break
                        else:
                            break
                    else:
                        break

    def get_queen_moves(self, r, c, moves):
        self.get_rook_moves(r, c, moves)
        self.get_bishop_moves(r, c, moves)

    def get_king_moves(self, r, c, moves):
        row_moves = (-1, -1, -1, 0, 0, 1, 1, 1)
        col_moves = (-1, 0, 1, -1, 1, -1, 0, 1)
        ally_color = "w" if self.white_to_move else "b"
        for i in range(8):
            end_row = r + row_moves[i]
            end_col = c + col_moves[i]
            if 0 <= end_row < 8 and 0 <= end_col < 8:
                end_piece = self.board[end_row][end_col]
                if end_piece is None or end_piece[0] != ally_color:
                    # Place king on target square and check if in check
                    if self.white_to_move:
                        self.white_king_location = (end_row, end_col)
                    else:
                        self.black_king_location = (end_row, end_col)
                    in_check, _, _ = self.check_for_pins_and_checks()
                    if not in_check:
                        moves.append(Move((r, c), (end_row, end_col), self.board))
                    # Reset king location
                    if self.white_to_move:
                        self.white_king_location = (r, c)
                    else:
                        self.black_king_location = (r, c)

    def get_castle_moves(self, r, c, moves):
        if self.is_in_check():
            return
        if (self.white_to_move and self.current_castle_rights.wks) or (not self.white_to_move and self.current_castle_rights.bks):
            self.get_kingside_castle_moves(r, c, moves)
        if (self.white_to_move and self.current_castle_rights.wqs) or (not self.white_to_move and self.current_castle_rights.bqs):
            self.get_queenside_castle_moves(r, c, moves)

    def get_kingside_castle_moves(self, r, c, moves):
        if self.board[r][c + 1] is None and self.board[r][c + 2] is None:
            if not self.square_under_attack(r, c + 1) and not self.square_under_attack(r, c + 2):
                moves.append(Move((r, c), (r, c + 2), self.board, is_castle=True))

    def get_queenside_castle_moves(self, r, c, moves):
        if self.board[r][c - 1] is None and self.board[r][c - 2] is None and self.board[r][c - 3] is None:
            if not self.square_under_attack(r, c - 1) and not self.square_under_attack(r, c - 2):
                moves.append(Move((r, c), (r, c - 2), self.board, is_castle=True))

    def square_under_attack(self, r, c):
        self.white_to_move = not self.white_to_move
        opp_moves = self.get_all_possible_moves()
        self.white_to_move = not self.white_to_move
        for move in opp_moves:
            if move.end_row == r and move.end_col == c:
                return True
        return False
