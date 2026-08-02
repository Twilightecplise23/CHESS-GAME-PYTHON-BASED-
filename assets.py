# pyrefly: ignore [missing-import]
import pygame
import math

class AssetManager:
    """
    Renders high-quality procedural chess pieces directly using Pygame drawing primitives.
    Guarantees crisp graphics at any square size with zero external asset dependencies.
    """
    def __init__(self, square_size=80):
        self.square_size = square_size
        self.piece_surfaces = {}
        self.render_all(square_size)

    def render_all(self, size):
        self.square_size = size
        pieces = ['P', 'N', 'B', 'R', 'Q', 'K']
        colors = ['w', 'b']
        
        for c in colors:
            for p in pieces:
                key = c + p
                self.piece_surfaces[key] = self._draw_piece(c, p, size)

    def get_piece(self, piece_code):
        return self.piece_surfaces.get(piece_code)

    def _draw_piece(self, color_prefix, piece_type, size):
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        is_white = (color_prefix == 'w')
        
        # Color Palettes
        if is_white:
            fill_color = (250, 252, 255)
            detail_color = (190, 200, 215)
            outline_color = (40, 44, 52)
            glow_color = (255, 255, 255, 120)
        else:
            fill_color = (36, 40, 50)
            detail_color = (80, 88, 105)
            outline_color = (220, 225, 235)
            glow_color = (0, 0, 0, 100)

        cx, cy = size / 2, size / 2
        scale = size / 80.0

        # Draw base for all pieces
        self._draw_base(surface, cx, cy, scale, fill_color, outline_color)

        if piece_type == 'P':
            self._draw_pawn(surface, cx, cy, scale, fill_color, outline_color, detail_color)
        elif piece_type == 'R':
            self._draw_rook(surface, cx, cy, scale, fill_color, outline_color, detail_color)
        elif piece_type == 'N':
            self._draw_knight(surface, cx, cy, scale, fill_color, outline_color, detail_color, is_white)
        elif piece_type == 'B':
            self._draw_bishop(surface, cx, cy, scale, fill_color, outline_color, detail_color)
        elif piece_type == 'Q':
            self._draw_queen(surface, cx, cy, scale, fill_color, outline_color, detail_color)
        elif piece_type == 'K':
            self._draw_king(surface, cx, cy, scale, fill_color, outline_color, detail_color)

        return surface

    def _draw_base(self, surf, cx, cy, scale, fill, outline):
        base_rect = pygame.Rect(cx - 24 * scale, cy + 22 * scale, 48 * scale, 10 * scale)
        pygame.draw.rect(surf, fill, base_rect, border_radius=int(3 * scale))
        pygame.draw.rect(surf, outline, base_rect, width=int(2 * scale), border_radius=int(3 * scale))

    def _draw_pawn(self, surf, cx, cy, scale, fill, outline, detail):
        # Body stem
        pts = [
            (cx - 16 * scale, cy + 22 * scale),
            (cx - 9 * scale, cy + 5 * scale),
            (cx + 9 * scale, cy + 5 * scale),
            (cx + 16 * scale, cy + 22 * scale)
        ]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, outline, pts, width=int(2 * scale))
        # Head sphere
        pygame.draw.circle(surf, fill, (int(cx), int(cy - 5 * scale)), int(13 * scale))
        pygame.draw.circle(surf, outline, (int(cx), int(cy - 5 * scale)), int(13 * scale), width=int(2 * scale))

    def _draw_rook(self, surf, cx, cy, scale, fill, outline, detail):
        # Body tower
        pts = [
            (cx - 18 * scale, cy + 22 * scale),
            (cx - 15 * scale, cy - 10 * scale),
            (cx + 15 * scale, cy - 10 * scale),
            (cx + 18 * scale, cy + 22 * scale)
        ]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, outline, pts, width=int(2 * scale))
        # Battlements top
        top_rect = pygame.Rect(cx - 18 * scale, cy - 22 * scale, 36 * scale, 12 * scale)
        pygame.draw.rect(surf, fill, top_rect)
        pygame.draw.rect(surf, outline, top_rect, width=int(2 * scale))
        # Cutouts
        c1 = pygame.Rect(cx - 10 * scale, cy - 22 * scale, 5 * scale, 6 * scale)
        c2 = pygame.Rect(cx + 5 * scale, cy - 22 * scale, 5 * scale, 6 * scale)
        pygame.draw.rect(surf, outline, c1, width=int(2 * scale))
        pygame.draw.rect(surf, outline, c2, width=int(2 * scale))

    def _draw_knight(self, surf, cx, cy, scale, fill, outline, detail, is_white):
        d = 1 if is_white else -1
        pts = [
            (cx - 18 * scale, cy + 22 * scale),
            (cx - 18 * scale, cy - 2 * scale),
            (cx - 10 * scale, cy - 18 * scale),
            (cx + 4 * scale, cy - 22 * scale),
            (cx + 18 * scale, cy - 10 * scale),
            (cx + 14 * scale, cy + 2 * scale),
            (cx + 4 * scale, cy - 2 * scale),
            (cx + 16 * scale, cy + 22 * scale)
        ]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, outline, pts, width=int(2 * scale))
        # Eye
        eye_pos = (int(cx + 4 * scale), int(cy - 12 * scale))
        pygame.draw.circle(surf, outline, eye_pos, int(3 * scale))

    def _draw_bishop(self, surf, cx, cy, scale, fill, outline, detail):
        # Body
        pts = [
            (cx - 17 * scale, cy + 22 * scale),
            (cx - 11 * scale, cy + 2 * scale),
            (cx + 11 * scale, cy + 2 * scale),
            (cx + 17 * scale, cy + 22 * scale)
        ]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, outline, pts, width=int(2 * scale))
        # Mitre head oval
        mitre_rect = pygame.Rect(cx - 13 * scale, cy - 20 * scale, 26 * scale, 24 * scale)
        pygame.draw.ellipse(surf, fill, mitre_rect)
        pygame.draw.ellipse(surf, outline, mitre_rect, width=int(2 * scale))
        # Small top ball
        pygame.draw.circle(surf, fill, (int(cx), int(cy - 22 * scale)), int(4 * scale))
        pygame.draw.circle(surf, outline, (int(cx), int(cy - 22 * scale)), int(4 * scale), width=int(2 * scale))
        # Mitre slot line
        pygame.draw.line(surf, outline, (cx - 5 * scale, cy - 12 * scale), (cx + 5 * scale, cy - 4 * scale), width=int(2 * scale))

    def _draw_queen(self, surf, cx, cy, scale, fill, outline, detail):
        # Body
        pts = [
            (cx - 19 * scale, cy + 22 * scale),
            (cx - 12 * scale, cy + 6 * scale),
            (cx + 12 * scale, cy + 6 * scale),
            (cx + 19 * scale, cy + 22 * scale)
        ]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, outline, pts, width=int(2 * scale))
        # Crown points
        crown_pts = [
            (cx - 18 * scale, cy + 6 * scale),
            (cx - 20 * scale, cy - 18 * scale),
            (cx - 10 * scale, cy - 8 * scale),
            (cx, cy - 24 * scale),
            (cx + 10 * scale, cy - 8 * scale),
            (cx + 20 * scale, cy - 18 * scale),
            (cx + 18 * scale, cy + 6 * scale)
        ]
        pygame.draw.polygon(surf, fill, crown_pts)
        pygame.draw.polygon(surf, outline, crown_pts, width=int(2 * scale))
        # Crown jewels (small circles)
        for (jx, jy) in [(-20, -18), (0, -24), (20, -18)]:
            pos = (int(cx + jx * scale), int(cy + jy * scale))
            pygame.draw.circle(surf, fill, pos, int(3 * scale))
            pygame.draw.circle(surf, outline, pos, int(3 * scale), width=int(1.5 * scale))

    def _draw_king(self, surf, cx, cy, scale, fill, outline, detail):
        # Body
        pts = [
            (cx - 20 * scale, cy + 22 * scale),
            (cx - 13 * scale, cy + 4 * scale),
            (cx + 13 * scale, cy + 4 * scale),
            (cx + 20 * scale, cy + 22 * scale)
        ]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, outline, pts, width=int(2 * scale))
        # Crown base
        cr_rect = pygame.Rect(cx - 16 * scale, cy - 14 * scale, 32 * scale, 20 * scale)
        pygame.draw.rect(surf, fill, cr_rect, border_radius=int(4 * scale))
        pygame.draw.rect(surf, outline, cr_rect, width=int(2 * scale), border_radius=int(4 * scale))
        # Cross on top
        px = int(cx)
        py = int(cy - 20 * scale)
        pygame.draw.line(surf, outline, (px - 6 * scale, py), (px + 6 * scale, py), width=int(3 * scale))
        pygame.draw.line(surf, outline, (px, py - 6 * scale), (px, py + 6 * scale), width=int(3 * scale))
