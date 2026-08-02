import pygame

THEMES = {
    'Wood': {
        'light': (240, 217, 181),
        'dark': (181, 136, 99),
        'highlight': (205, 210, 106, 160),
        'last_move': (205, 210, 106, 120),
        'check': (235, 75, 75, 180),
        'bg': (35, 38, 45),
        'panel_bg': (45, 50, 60),
        'accent': (212, 163, 89)
    },
    'Dark Cyber': {
        'light': (46, 52, 64),
        'dark': (26, 28, 35),
        'highlight': (0, 229, 255, 140),
        'last_move': (0, 229, 255, 90),
        'check': (255, 46, 99, 180),
        'bg': (15, 17, 23),
        'panel_bg': (24, 27, 36),
        'accent': (0, 229, 255)
    },
    'Emerald': {
        'light': (232, 237, 249),
        'dark': (87, 150, 120),
        'highlight': (247, 192, 74, 160),
        'last_move': (247, 192, 74, 110),
        'check': (235, 75, 75, 180),
        'bg': (28, 40, 36),
        'panel_bg': (38, 52, 47),
        'accent': (87, 150, 120)
    },
    'Classic': {
        'light': (234, 233, 210),
        'dark': (75, 115, 153),
        'highlight': (246, 246, 105, 160),
        'last_move': (246, 246, 105, 110),
        'check': (235, 75, 75, 180),
        'bg': (30, 34, 42),
        'panel_bg': (40, 46, 56),
        'accent': (75, 115, 153)
    }
}


class Button:
    def __init__(self, rect, text, callback, bg_color=(60, 66, 80), text_color=(240, 240, 240)):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.callback = callback
        self.bg_color = bg_color
        self.text_color = text_color
        self.is_hovered = False

    def draw(self, surface, font):
        color = (min(255, self.bg_color[0] + 30),
                 min(255, self.bg_color[1] + 30),
                 min(255, self.bg_color[2] + 30)) if self.is_hovered else self.bg_color
        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        pygame.draw.rect(surface, (100, 110, 130), self.rect, width=1, border_radius=6)

        txt_surf = font.render(self.text, True, self.text_color)
        txt_rect = txt_surf.get_rect(center=self.rect.center)
        surface.blit(txt_surf, txt_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.callback()


class UI:
    def __init__(self, screen_width, screen_height, board_size):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.board_size = board_size
        self.sq_size = board_size // 8

        self.theme_name = 'Wood'
        self.theme = THEMES[self.theme_name]

        # Fonts
        pygame.font.init()
        self.font_large = pygame.font.SysFont('Segoe UI, Arial', 24, bold=True)
        self.font_medium = pygame.font.SysFont('Segoe UI, Arial', 18, bold=True)
        self.font_small = pygame.font.SysFont('Segoe UI, Arial', 14)
        self.font_board = pygame.font.SysFont('Segoe UI, Arial', 12, bold=True)

        self.flipped = False

    def draw_board(self, surface, selected_sq, valid_moves, last_move, king_in_check):
        colors = [self.theme['light'], self.theme['dark']]
        
        # 1. Draw Squares
        for r in range(8):
            for c in range(8):
                draw_r = 7 - r if self.flipped else r
                draw_c = 7 - c if self.flipped else c
                color = colors[(draw_r + draw_c) % 2]
                rect = pygame.Rect(c * self.sq_size, r * self.sq_size, self.sq_size, self.sq_size)
                pygame.draw.rect(surface, color, rect)

        # 2. Draw Rank and File coordinates
        files = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']
        ranks = ['8', '7', '6', '5', '4', '3', '2', '1']
        if self.flipped:
            files.reverse()
            ranks.reverse()

        for i in range(8):
            # File labels (bottom)
            txt = self.font_board.render(files[i], True, (120, 130, 140))
            surface.blit(txt, (i * self.sq_size + self.sq_size - 14, 8 * self.sq_size - 16))
            # Rank labels (top-left)
            txt = self.font_board.render(ranks[i], True, (120, 130, 140))
            surface.blit(txt, (4, i * self.sq_size + 4))

        # 3. Highlight Last Move
        if last_move:
            for sq in [(last_move.start_row, last_move.start_col), (last_move.end_row, last_move.end_col)]:
                r, c = sq
                draw_r = 7 - r if self.flipped else r
                draw_c = 7 - c if self.flipped else c
                s = pygame.Surface((self.sq_size, self.sq_size), pygame.SRCALPHA)
                s.fill(self.theme['last_move'])
                surface.blit(s, (draw_c * self.sq_size, draw_r * self.sq_size))

        # 4. Highlight Selected Square
        if selected_sq:
            r, c = selected_sq
            draw_r = 7 - r if self.flipped else r
            draw_c = 7 - c if self.flipped else c
            s = pygame.Surface((self.sq_size, self.sq_size), pygame.SRCALPHA)
            s.fill(self.theme['highlight'])
            surface.blit(s, (draw_c * self.sq_size, draw_r * self.sq_size))

        # 5. Highlight King in Check
        if king_in_check:
            r, c = king_in_check
            draw_r = 7 - r if self.flipped else r
            draw_c = 7 - c if self.flipped else c
            s = pygame.Surface((self.sq_size, self.sq_size), pygame.SRCALPHA)
            s.fill(self.theme['check'])
            surface.blit(s, (draw_c * self.sq_size, draw_r * self.sq_size))

        # 6. Highlight Legal Move targets
        if selected_sq and valid_moves:
            for move in valid_moves:
                if move.start_row == selected_sq[0] and move.start_col == selected_sq[1]:
                    r, c = move.end_row, move.end_col
                    draw_r = 7 - r if self.flipped else r
                    draw_c = 7 - c if self.flipped else c
                    center = (int(draw_c * self.sq_size + self.sq_size / 2),
                              int(draw_r * self.sq_size + self.sq_size / 2))
                    
                    s = pygame.Surface((self.sq_size, self.sq_size), pygame.SRCALPHA)
                    if move.piece_captured:
                        # Circle ring for captures
                        pygame.draw.circle(s, (240, 70, 70, 180), (self.sq_size // 2, self.sq_size // 2), self.sq_size // 2 - 4, width=5)
                    else:
                        # Solid dot for quiet moves
                        pygame.draw.circle(s, (40, 180, 120, 160), (self.sq_size // 2, self.sq_size // 2), self.sq_size // 6)
                    surface.blit(s, (draw_c * self.sq_size, draw_r * self.sq_size))

    def draw_pieces(self, surface, board, asset_manager, dragging_piece=None):
        for r in range(8):
            for c in range(8):
                piece = board[r][c]
                if piece:
                    if dragging_piece and dragging_piece['pos'] == (r, c):
                        continue  # Skip piece currently being dragged
                    draw_r = 7 - r if self.flipped else r
                    draw_c = 7 - c if self.flipped else c
                    img = asset_manager.get_piece(piece)
                    if img:
                        surface.blit(img, (draw_c * self.sq_size, draw_r * self.sq_size))

        # Draw currently dragged piece at mouse position
        if dragging_piece:
            img = asset_manager.get_piece(dragging_piece['piece'])
            if img:
                mx, my = dragging_piece['mouse_pos']
                surface.blit(img, (mx - self.sq_size // 2, my - self.sq_size // 2))

    def draw_sidebar(self, surface, game_state, white_time, black_time, game_mode, ai_diff, buttons):
        panel_rect = pygame.Rect(self.board_size, 0, self.screen_width - self.board_size, self.screen_height)
        pygame.draw.rect(surface, self.theme['panel_bg'], panel_rect)
        pygame.draw.line(surface, (60, 66, 80), (self.board_size, 0), (self.board_size, self.screen_height), width=2)

        x_start = self.board_size + 20
        y = 20

        # Title
        title_surf = self.font_large.render("CHESS MASTER", True, (250, 250, 250))
        surface.blit(title_surf, (x_start, y))
        y += 40

        # Status / Turn Indicator
        turn_str = "White to Move" if game_state.white_to_move else "Black to Move"
        status_color = (240, 240, 240) if game_state.white_to_move else (180, 190, 200)
        turn_surf = self.font_medium.render(f"Turn: {turn_str}", True, status_color)
        surface.blit(turn_surf, (x_start, y))
        y += 35

        # Timers Display Box
        timer_box = pygame.Rect(x_start, y, 220, 65)
        pygame.draw.rect(surface, (30, 34, 44), timer_box, border_radius=8)
        pygame.draw.rect(surface, (70, 78, 95), timer_box, width=1, border_radius=8)

        def format_time(s):
            m, sec = divmod(int(s), 60)
            return f"{m:02d}:{sec:02d}"

        w_str = f"White: {format_time(white_time)}"
        b_str = f"Black: {format_time(black_time)}"
        w_col = (0, 230, 180) if game_state.white_to_move else (180, 180, 180)
        b_col = (0, 230, 180) if not game_state.white_to_move else (180, 180, 180)

        surface.blit(self.font_medium.render(w_str, True, w_col), (x_start + 15, y + 10))
        surface.blit(self.font_medium.render(b_str, True, b_col), (x_start + 15, y + 35))
        y += 80

        # Game Mode & AI Info
        mode_surf = self.font_small.render(f"Mode: {game_mode} ({ai_diff if game_mode == 'VS AI' else 'Local'})", True, (170, 180, 195))
        surface.blit(mode_surf, (x_start, y))
        y += 25

        # Theme Info
        theme_surf = self.font_small.render(f"Theme: {self.theme_name}", True, (170, 180, 195))
        surface.blit(theme_surf, (x_start, y))
        y += 35

        # Buttons
        for btn in buttons:
            btn.draw(surface, self.font_small)

        # Move History Box
        y += 180
        hist_title = self.font_medium.render("Move History", True, (230, 230, 230))
        surface.blit(hist_title, (x_start, y))
        y += 28

        hist_box = pygame.Rect(x_start, y, 220, 170)
        pygame.draw.rect(surface, (25, 28, 36), hist_box, border_radius=6)
        pygame.draw.rect(surface, (50, 56, 70), hist_box, width=1, border_radius=6)

        # Render recent move pairs
        moves = game_state.move_log
        start_idx = max(0, len(moves) - 16)
        line_y = y + 10
        pair_num = (start_idx // 2) + 1

        for i in range(start_idx, len(moves), 2):
            w_move = moves[i].get_chess_notation()
            b_move = moves[i+1].get_chess_notation() if i + 1 < len(moves) else ""
            move_text = f"{pair_num}. {w_move}  {b_move}"
            txt_s = self.font_small.render(move_text, True, (200, 210, 225))
            surface.blit(txt_s, (x_start + 12, line_y))
            line_y += 18
            pair_num += 1
            if line_y > y + 150:
                break
