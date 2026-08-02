import sys
import pygame

from chess_engine import GameState, Move
from assets import AssetManager
from sound_effects import SoundManager
from ui_components import UI, Button, THEMES
from ai_engine import AIBot

BOARD_SIZE = 640
SIDEBAR_WIDTH = 260
WINDOW_WIDTH = BOARD_SIZE + SIDEBAR_WIDTH
WINDOW_HEIGHT = BOARD_SIZE
FPS = 60


class ChessGame:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Python Chess Master")
        
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        self.game_state = GameState()
        self.asset_manager = AssetManager(square_size=BOARD_SIZE // 8)
        self.sound_manager = SoundManager()
        self.ui = UI(WINDOW_WIDTH, WINDOW_HEIGHT, BOARD_SIZE)
        self.ai_bot = AIBot(difficulty='Medium')

        self.game_mode = 'VS AI'  # 'VS AI' or 'Player vs Player'
        self.ai_difficulty = 'Medium'
        self.human_color = 'w'

        self.selected_sq = None
        self.valid_moves = []
        self.dragging_piece = None

        # Pawn Promotion Modal state
        self.pending_promotion_move = None
        self.promotion_choice = 'Q'

        # Timers (in seconds)
        self.time_control = 300  # 5 minutes
        self.white_time = self.time_control
        self.black_time = self.time_control
        self.last_tick_time = pygame.time.get_ticks()

        self.game_over = False
        self.game_over_reason = ""

        # Setup Sidebar Buttons
        self.buttons = []
        self._init_buttons()

    def _init_buttons(self):
        bx = BOARD_SIZE + 20
        bw = 100
        bh = 32

        # Row 1: Undo & Restart
        self.btn_undo = Button((bx, 200, bw, bh), "Undo", self.on_undo_click)
        self.btn_restart = Button((bx + 110, 200, bw, bh), "Restart", self.on_restart_click)

        # Row 2: Mode & Difficulty
        self.btn_mode = Button((bx, 240, bw, bh), f"Mode: {self.game_mode}", self.on_mode_toggle)
        self.btn_diff = Button((bx + 110, 240, bw, bh), f"Diff: {self.ai_difficulty}", self.on_diff_toggle)

        # Row 3: Theme & Flip
        self.btn_theme = Button((bx, 280, bw, bh), "Theme", self.on_theme_toggle)
        self.btn_flip = Button((bx + 110, 280, bw, bh), "Flip Board", self.on_flip_toggle)

        self.buttons = [self.btn_undo, self.btn_restart, self.btn_mode, self.btn_diff, self.btn_theme, self.btn_flip]

    def on_undo_click(self):
        if self.game_over:
            self.game_over = False

        if self.game_mode == 'VS AI':
            self.game_state.undo_move()  # Undo AI move
            self.game_state.undo_move()  # Undo Player move
        else:
            self.game_state.undo_move()

        self.selected_sq = None
        self.valid_moves = self.game_state.get_valid_moves()

    def on_restart_click(self):
        self.game_state = GameState()
        self.selected_sq = None
        self.valid_moves = self.game_state.get_valid_moves()
        self.white_time = self.time_control
        self.black_time = self.time_control
        self.game_over = False
        self.game_over_reason = ""
        self.last_tick_time = pygame.time.get_ticks()

    def on_mode_toggle(self):
        self.game_mode = 'Player vs Player' if self.game_mode == 'VS AI' else 'VS AI'
        self.btn_mode.text = f"Mode: {'AI' if self.game_mode == 'VS AI' else 'PvP'}"

    def on_diff_toggle(self):
        diffs = ['Easy', 'Medium', 'Hard']
        idx = (diffs.index(self.ai_difficulty) + 1) % len(diffs)
        self.ai_difficulty = diffs[idx]
        self.ai_bot.set_difficulty(self.ai_difficulty)
        self.btn_diff.text = f"Diff: {self.ai_difficulty}"

    def on_theme_toggle(self):
        themes = list(THEMES.keys())
        idx = (themes.index(self.ui.theme_name) + 1) % len(themes)
        self.ui.theme_name = themes[idx]
        self.ui.theme = THEMES[self.ui.theme_name]

    def on_flip_toggle(self):
        self.ui.flipped = not self.ui.flipped

    def run(self):
        self.valid_moves = self.game_state.get_valid_moves()

        while True:
            dt = self.clock.tick(FPS)
            self._update_timers()
            self._handle_events()

            # AI Move execution
            if not self.game_over and self.game_mode == 'VS AI':
                is_ai_turn = (self.game_state.white_to_move and self.human_color == 'b') or \
                             (not self.game_state.white_to_move and self.human_color == 'w')
                if is_ai_turn:
                    pygame.display.flip()  # Ensure frame renders before AI thinks
                    ai_move = self.ai_bot.select_move(self.game_state, self.valid_moves)
                    if ai_move:
                        self.execute_move(ai_move)

            self.render()

    def _update_timers(self):
        if self.game_over:
            return

        now = pygame.time.get_ticks()
        elapsed = (now - self.last_tick_time) / 1000.0
        self.last_tick_time = now

        if self.game_state.white_to_move:
            self.white_time = max(0.0, self.white_time - elapsed)
            if self.white_time <= 0:
                self.game_over = True
                self.game_over_reason = "Black wins on time!"
                self.sound_manager.play('game_over')
        else:
            self.black_time = max(0.0, self.black_time - elapsed)
            if self.black_time <= 0:
                self.game_over = True
                self.game_over_reason = "White wins on time!"
                self.sound_manager.play('game_over')

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # Handle Promotion Modal selection
            if self.pending_promotion_move:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        self._complete_promotion('Q')
                    elif event.key == pygame.K_r:
                        self._complete_promotion('R')
                    elif event.key == pygame.K_b:
                        self._complete_promotion('B')
                    elif event.key == pygame.K_n:
                        self._complete_promotion('N')
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = event.pos
                    # Promotion popup click check
                    if 200 <= mx <= 440 and 260 <= my <= 380:
                        choice_idx = (mx - 200) // 60
                        choices = ['Q', 'R', 'B', 'N']
                        if 0 <= choice_idx < 4:
                            self._complete_promotion(choices[choice_idx])
                continue

            # Pass events to buttons
            for btn in self.buttons:
                btn.handle_event(event)

            if self.game_over:
                continue

            # Mouse Board Interactions
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                if mx < BOARD_SIZE:
                    col = mx // (BOARD_SIZE // 8)
                    row = my // (BOARD_SIZE // 8)
                    if self.ui.flipped:
                        col = 7 - col
                        row = 7 - row

                    piece = self.game_state.board[row][col]
                    is_own_piece = piece and ((piece[0] == 'w' and self.game_state.white_to_move) or
                                             (piece[0] == 'b' and not self.game_state.white_to_move))

                    if self.selected_sq == (row, col):
                        self.selected_sq = None
                        self.dragging_piece = None
                    elif is_own_piece:
                        self.selected_sq = (row, col)
                        self.dragging_piece = {'piece': piece, 'pos': (row, col), 'mouse_pos': (mx, my)}
                    elif self.selected_sq:
                        # Attempt move
                        move = Move(self.selected_sq, (row, col), self.game_state.board,
                                    is_en_passant=self._check_en_passant(self.selected_sq, (row, col)))
                        self._try_make_player_move(move)
                        self.selected_sq = None
                        self.dragging_piece = None

            elif event.type == pygame.MOUSEMOTION:
                if self.dragging_piece:
                    self.dragging_piece['mouse_pos'] = event.pos

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if self.dragging_piece:
                    mx, my = event.pos
                    if mx < BOARD_SIZE:
                        col = mx // (BOARD_SIZE // 8)
                        row = my // (BOARD_SIZE // 8)
                        if self.ui.flipped:
                            col = 7 - col
                            row = 7 - row

                        if (row, col) != self.dragging_piece['pos']:
                            move = Move(self.dragging_piece['pos'], (row, col), self.game_state.board,
                                        is_en_passant=self._check_en_passant(self.dragging_piece['pos'], (row, col)))
                            self._try_make_player_move(move)

                    self.selected_sq = None
                    self.dragging_piece = None

    def _check_en_passant(self, start_sq, end_sq):
        piece = self.game_state.board[start_sq[0]][start_sq[1]]
        if piece and piece[1] == 'P':
            if end_sq == self.game_state.en_passant_possible:
                return True
        return False

    def _try_make_player_move(self, move):
        for valid_move in self.valid_moves:
            if move == valid_move:
                if valid_move.is_pawn_promotion:
                    self.pending_promotion_move = valid_move
                else:
                    self.execute_move(valid_move)
                break

    def _complete_promotion(self, choice):
        if self.pending_promotion_move:
            self.pending_promotion_move.promotion_choice = choice
            self.execute_move(self.pending_promotion_move)
            self.pending_promotion_move = None

    def execute_move(self, move):
        is_capture = move.piece_captured is not None
        is_castle = move.is_castle

        self.game_state.make_move(move)
        self.valid_moves = self.game_state.get_valid_moves()

        # Play sound effects
        if self.game_state.is_in_check():
            if len(self.valid_moves) == 0:
                self.game_over = True
                winner = "Black" if self.game_state.white_to_move else "White"
                self.game_over_reason = f"Checkmate! {winner} wins!"
                self.sound_manager.play('game_over')
            else:
                self.sound_manager.play('check')
        elif len(self.valid_moves) == 0:
            self.game_over = True
            self.game_over_reason = "Stalemate! Game Draw."
            self.sound_manager.play('game_over')
        elif is_castle:
            self.sound_manager.play('castle')
        elif is_capture:
            self.sound_manager.play('capture')
        else:
            self.sound_manager.play('move')

    def render(self):
        self.screen.fill(self.ui.theme['bg'])

        last_move = self.game_state.move_log[-1] if self.game_state.move_log else None
        king_in_check = None
        if self.game_state.is_in_check():
            king_in_check = self.game_state.white_king_location if self.game_state.white_to_move else self.game_state.black_king_location

        # Draw Board & Pieces
        self.ui.draw_board(self.screen, self.selected_sq, self.valid_moves, last_move, king_in_check)
        self.ui.draw_pieces(self.screen, self.game_state.board, self.asset_manager, self.dragging_piece)

        # Draw Sidebar UI
        self.ui.draw_sidebar(self.screen, self.game_state, self.white_time, self.black_time,
                             self.game_mode, self.ai_difficulty, self.buttons)

        # Render Pawn Promotion Overlay Modal
        if self.pending_promotion_move:
            self._render_promotion_modal()

        # Render Game Over Overlay Modal
        if self.game_over:
            self._render_game_over_modal()

        pygame.display.flip()

    def _render_promotion_modal(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))

        modal_rect = pygame.Rect(180, 240, 280, 140)
        pygame.draw.rect(self.screen, (40, 46, 58), modal_rect, border_radius=10)
        pygame.draw.rect(self.screen, (0, 229, 255), modal_rect, width=2, border_radius=10)

        title = self.ui.font_medium.render("Pawn Promotion", True, (250, 250, 250))
        self.screen.blit(title, (modal_rect.x + 75, modal_rect.y + 15))

        choices = ['Q', 'R', 'B', 'N']
        color_prefix = 'w' if not self.game_state.white_to_move else 'b'

        for i, choice in enumerate(choices):
            box = pygame.Rect(modal_rect.x + 20 + i * 62, modal_rect.y + 55, 54, 54)
            pygame.draw.rect(self.screen, (60, 68, 84), box, border_radius=6)
            pygame.draw.rect(self.screen, (100, 110, 130), box, width=1, border_radius=6)
            piece_img = self.asset_manager.get_piece(color_prefix + choice)
            if piece_img:
                scaled = pygame.transform.smoothscale(piece_img, (54, 54))
                self.screen.blit(scaled, box.topleft)

    def _render_game_over_modal(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        self.screen.blit(overlay, (0, 0))

        modal_rect = pygame.Rect(160, 220, 320, 160)
        pygame.draw.rect(self.screen, (32, 36, 46), modal_rect, border_radius=12)
        pygame.draw.rect(self.screen, (255, 215, 0), modal_rect, width=2, border_radius=12)

        t1 = self.ui.font_large.render("GAME OVER", True, (255, 215, 0))
        t2 = self.ui.font_medium.render(self.game_over_reason, True, (240, 240, 240))
        t3 = self.ui.font_small.render("Click 'Restart' or 'Undo' on the sidebar", True, (170, 180, 195))

        self.screen.blit(t1, t1.get_rect(center=(modal_rect.centerx, modal_rect.y + 35)))
        self.screen.blit(t2, t2.get_rect(center=(modal_rect.centerx, modal_rect.y + 75)))
        self.screen.blit(t3, t3.get_rect(center=(modal_rect.centerx, modal_rect.y + 115)))


if __name__ == '__main__':
    game = ChessGame()
    game.run()
