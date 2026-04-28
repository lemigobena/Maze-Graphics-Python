import pygame
import sys
import random
import math
from maze_logic import Maze, Direction

# Exact CSS Colors
COLOR_BG = (15, 23, 42)         # #0f172a
COLOR_SURFACE = (30, 41, 59)    # #1e293b
COLOR_SURFACE_HOVER = (51, 65, 85) # #334155
COLOR_PRIMARY = (59, 130, 246)  # #3b82f6
COLOR_PRIMARY_HOVER = (37, 99, 235) # #2563eb
COLOR_SECONDARY = (16, 185, 129) # #10b981
COLOR_SECONDARY_HOVER = (5, 150, 105) # #059669
COLOR_TEXT = (248, 250, 252)    # #f8fafc
COLOR_TEXT_MUTED = (148, 163, 184) # #94a3b8
COLOR_BORDER = (51, 65, 85)     # #334155
COLOR_PATH = (239, 68, 68)      # #ef4444
COLOR_DEADEND = (59, 130, 246)  # #3b82f6
COLOR_WALL = (255, 255, 255)
COLOR_GEN_DOT = (234, 179, 8)   # #eab308

# Virtual Dimensions
VIRTUAL_WIDTH = 1300
VIRTUAL_HEIGHT = 950 # Reduced since stack panel is gone
CONTENT_WIDTH = 1040
CONTENT_OFFSET_X = (VIRTUAL_WIDTH - CONTENT_WIDTH) // 2
FPS = 60

class UIElement:
    def __init__(self, x, y, w, h, id=""):
        self.rect = pygame.Rect(x, y, w, h)
        self.id = id
        self.hovered = False

class Button(UIElement):
    def __init__(self, x, y, w, h, label, id, style="primary", enabled=True):
        super().__init__(x, y, w, h, id)
        self.label = label
        self.style = style
        self.enabled = enabled

class Dropdown(UIElement):
    def __init__(self, x, y, w, h, options, curr_idx, id):
        super().__init__(x, y, w, h, id)
        self.options = options
        self.curr_idx = curr_idx
        self.expanded = False

class Slider(UIElement):
    def __init__(self, x, y, w, h, min_val, max_val, curr_val, label, id):
        super().__init__(x, y, w, h, id)
        self.min_val = min_val
        self.max_val = max_val
        self.curr_val = curr_val
        self.dragging = False
        self.label = label

class InputNumber(UIElement):
    def __init__(self, x, y, w, h, val, id):
        super().__init__(x, y, w, h, id)
        self.val = val

class Checkbox(UIElement):
    def __init__(self, x, y, label, id, checked=False):
        super().__init__(x, y, 20, 20, id)
        self.label = label
        self.checked = checked

class MazeApp:
    def __init__(self):
        pygame.init()
        info = pygame.display.Info()
        self.win_w = min(VIRTUAL_WIDTH, info.current_w - 50)
        self.win_h = min(900, info.current_h - 100)
        self.screen = pygame.display.set_mode((self.win_w, self.win_h), pygame.RESIZABLE)
        pygame.display.set_caption("Maze Generator & Solver")
        self.virtual_screen = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
        self.clock = pygame.time.Clock()
        self.scroll_y = 0
        self.font_h1 = pygame.font.SysFont("Arial", 42, bold=True)
        self.font_h2 = pygame.font.SysFont("Arial", 20, bold=True)
        self.font_label = pygame.font.SysFont("Arial", 14, bold=True)
        self.font_ui = pygame.font.SysFont("Arial", 16)
        self.font_stat_val = pygame.font.SysFont("Arial", 28, bold=True)
        self.font_mono = pygame.font.SysFont("Courier New", 14)
        self.font_emoji = pygame.font.SysFont("notocoloremoji", 32)
        self.rows, self.cols = 20, 20
        self.gen_type, self.solver_type = "dfs", "backtrack"
        self.challenge_mode, self.step_mode = False, False
        self.speed = 250
        self.maze = Maze(self.rows, self.cols)
        self.is_animating = False
        self.current_algo, self.algo_state = None, None
        self.status_text = "Ready"
        self.stats = {"path": 0, "visited": 0, "backtracks": 0}
        self.sidebar_width, self.padding, self.canvas_size = 300, 30, 640
        self.elements = []
        self.setup_ui()
        self.calculate_grid()

    def setup_ui(self):
        self.elements = []
        sx, sy = CONTENT_OFFSET_X, 140
        # Increased vertical spacing (sy offsets)
        self.elements.append(InputNumber(sx + 100, sy + 60, 60, 32, self.rows, "rows"))
        self.elements.append(Button(sx + 175, sy + 60, 32, 32, "-", "rows_dec", "surface_hover"))
        self.elements.append(Button(sx + 215, sy + 60, 32, 32, "+", "rows_inc", "surface_hover"))
        
        self.elements.append(InputNumber(sx + 100, sy + 110, 60, 32, self.cols, "cols"))
        self.elements.append(Button(sx + 175, sy + 110, 32, 32, "-", "cols_dec", "surface_hover"))
        self.elements.append(Button(sx + 215, sy + 110, 32, 32, "+", "cols_inc", "surface_hover"))
        
        self.drop_gen = Dropdown(sx + 20, sy + 180, 260, 38, ["DFS (Stack) - Tortuous", "BFS (Queue) - Spreading"], 0, "gen_drop")
        self.drop_solve = Dropdown(sx + 20, sy + 250, 260, 38, ["Backtracking (Stack)", "Shoulder-to-Wall"], 0, "solve_drop")
        self.elements.append(self.drop_gen); self.elements.append(self.drop_solve)
        
        self.elements.append(Checkbox(sx + 20, sy + 305, "Challenge Mode (Cycles)", "challenge", self.challenge_mode))
        self.elements.append(Slider(sx + 20, sy + 375, 260, 8, 0, 500, self.speed, "Animation Delay", "speed_slider"))
        self.elements.append(Checkbox(sx + 20, sy + 415, "Step-by-Step Mode", "step_mode", self.step_mode))
        
        self.btn_next = Button(sx + 20, sy + 465, 260, 45, "Next Step", "next_step", "secondary", enabled=False)
        self.btn_generate = Button(sx + 20, sy + 525, 260, 45, "Generate Maze", "generate", "primary")
        self.btn_solve = Button(sx + 20, sy + 585, 260, 45, "Solve Maze", "solve", "primary", enabled=True)
        self.elements.append(self.btn_next); self.elements.append(self.btn_generate); self.elements.append(self.btn_solve)
        
        # Stack panel removed

    def calculate_grid(self):
        self.cell_size = min(self.canvas_size / self.cols, self.canvas_size / self.rows)
        mx, my = CONTENT_OFFSET_X + self.sidebar_width + 40, 140
        self.x_offset = mx + 10 + (self.canvas_size - (self.cols * self.cell_size)) / 2
        self.y_offset = my + 10 + (self.canvas_size - (self.rows * self.cell_size)) / 2

    def draw_rounded_panel(self, rect, title=""):
        pygame.draw.rect(self.virtual_screen, (0, 0, 0, 80), rect.move(0, 4), border_radius=16)
        pygame.draw.rect(self.virtual_screen, COLOR_SURFACE, rect, border_radius=16)
        pygame.draw.rect(self.virtual_screen, COLOR_BORDER, rect, 1, border_radius=16)
        if title:
            surf = self.font_h2.render(title, True, (226, 232, 240))
            self.virtual_screen.blit(surf, (rect.x + 20, rect.y + 15))
            pygame.draw.line(self.virtual_screen, COLOR_BORDER, (rect.x + 20, rect.y + 45), (rect.right - 20, rect.y + 45), 1)

    def draw_ui(self):
        self.virtual_screen.fill(COLOR_BG)
        # Header
        t_surf = self.font_h1.render("Maze Generator & Solver", True, (255, 255, 255))
        w, h = t_surf.get_size()
        grad = pygame.Surface((w, h), pygame.SRCALPHA)
        c1, c2 = (96, 165, 250), (52, 211, 153)
        for i in range(w):
            ratio = i/w
            pygame.draw.line(grad, tuple(int(c1[j]*(1-ratio)+c2[j]*ratio) for j in range(3)), (i, 0), (i, h))
        grad.blit(t_surf, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
        self.virtual_screen.blit(grad, (VIRTUAL_WIDTH//2 - w//2, 30))
        p_surf = self.font_ui.render("A visualization of maze generation and solving algorithms.", True, COLOR_TEXT_MUTED)
        self.virtual_screen.blit(p_surf, (VIRTUAL_WIDTH//2 - p_surf.get_width()//2, 85))
        
        sx, sy = CONTENT_OFFSET_X, 140
        self.draw_rounded_panel(pygame.Rect(sx, sy, 300, 640), "Configuration") # Taller panel
        self.virtual_screen.blit(self.font_label.render("Rows:", True, COLOR_TEXT_MUTED), (sx + 20, sy + 68))
        self.virtual_screen.blit(self.font_label.render("Columns:", True, COLOR_TEXT_MUTED), (sx + 20, sy + 118))
        self.virtual_screen.blit(self.font_label.render("Generation Algorithm:", True, COLOR_TEXT_MUTED), (sx + 20, sy + 155))
        self.virtual_screen.blit(self.font_label.render("Solver Algorithm:", True, COLOR_TEXT_MUTED), (sx + 20, sy + 225))
        
        mx, my = sx + self.sidebar_width + 40, sy
        self.draw_rounded_panel(pygame.Rect(mx, my, self.canvas_size + 20, self.canvas_size + 20))
        pygame.draw.rect(self.virtual_screen, COLOR_BG, pygame.Rect(mx + 10, my + 10, self.canvas_size, self.canvas_size), border_radius=12)
        sr = pygame.Rect(mx, my + self.canvas_size + 40, self.canvas_size + 20, 100)
        self.draw_rounded_panel(sr)
        ls, vs = ["PATH LENGTH", "CELLS VISITED", "BACKTRACKS / TURNS"], [self.stats["path"], self.stats["visited"], self.stats["backtracks"]]
        for i in range(3):
            x = mx + (i + 0.5) * (sr.w / 3)
            self.virtual_screen.blit(self.font_label.render(ls[i], True, COLOR_TEXT_MUTED), (x - 60, sr.y + 25))
            self.virtual_screen.blit(self.font_stat_val.render(str(vs[i]), True, COLOR_PRIMARY), (x - 20, sr.y + 45))
        st_rect = pygame.Rect(sx, sy + 660, 300, 55)
        self.draw_rounded_panel(st_rect)
        st_surf = self.font_ui.render(self.status_text, True, COLOR_TEXT)
        self.virtual_screen.blit(st_surf, st_surf.get_rect(center=st_rect.center))

        # Stack visualization removed

        # Draw base UI elements
        for el in self.elements:
            if isinstance(el, Button):
                bg = COLOR_PRIMARY if el.style=="primary" else (COLOR_SECONDARY if el.style=="secondary" else (COLOR_SURFACE_HOVER if el.style=="surface_hover" else COLOR_SURFACE))
                if el.hovered and el.enabled: bg = COLOR_PRIMARY_HOVER if el.style=="primary" else (COLOR_SECONDARY_HOVER if el.style=="secondary" else (COLOR_SURFACE_HOVER if el.style=="surface_hover" else COLOR_SURFACE_HOVER))
                if not el.enabled: bg = (bg[0]//3, bg[1]//3, bg[2]//3)
                pygame.draw.rect(self.virtual_screen, bg, el.rect, border_radius=8)
                l_surf = self.font_ui.render(el.label, True, COLOR_TEXT)
                self.virtual_screen.blit(l_surf, l_surf.get_rect(center=el.rect.center))
            elif isinstance(el, Checkbox):
                pygame.draw.rect(self.virtual_screen, COLOR_BG, el.rect, border_radius=4)
                if el.checked: pygame.draw.rect(self.virtual_screen, COLOR_PRIMARY, el.rect.inflate(-8, -8), border_radius=2)
                self.virtual_screen.blit(self.font_ui.render(el.label, True, COLOR_TEXT_MUTED), (el.rect.right+10, el.rect.y+2))
            elif isinstance(el, InputNumber):
                pygame.draw.rect(self.virtual_screen, COLOR_BG, el.rect, border_radius=6)
                s = self.font_ui.render(str(el.val), True, COLOR_TEXT); self.virtual_screen.blit(s, s.get_rect(center=el.rect.center))
            elif isinstance(el, Slider):
                self.virtual_screen.blit(self.font_label.render(f"{el.label} (ms): {int(el.curr_val)}", True, COLOR_TEXT_MUTED), (el.rect.x, el.rect.y-25))
                pygame.draw.rect(self.virtual_screen, COLOR_BORDER, el.rect, border_radius=4)
                hx = el.rect.x + (el.curr_val - el.min_val) / max(1, el.max_val-el.min_val) * el.rect.w
                pygame.draw.circle(self.virtual_screen, COLOR_PRIMARY, (int(hx), el.rect.centery), 10)
            elif isinstance(el, Dropdown):
                pygame.draw.rect(self.virtual_screen, COLOR_SURFACE_HOVER if el.hovered else COLOR_SURFACE, el.rect, border_radius=8)
                pygame.draw.rect(self.virtual_screen, COLOR_BORDER, el.rect, 1, border_radius=8)
                t = self.font_ui.render(el.options[el.curr_idx], True, COLOR_TEXT)
                self.virtual_screen.blit(t, t.get_rect(center=el.rect.center))
                pygame.draw.polygon(self.virtual_screen, COLOR_TEXT_MUTED, [(el.rect.right-20, el.rect.centery-3), (el.rect.right-10, el.rect.centery-3), (el.rect.right-15, el.rect.centery+3)])

        # Draw expanded parts of dropdowns LAST
        for el in self.elements:
            if isinstance(el, Dropdown) and el.expanded:
                for i, opt in enumerate(el.options):
                    opt_rect = pygame.Rect(el.rect.x, el.rect.bottom + i * 35, el.rect.w, 35)
                    m_pos_adj = (pygame.mouse.get_pos()[0]-max(0,(self.win_w-VIRTUAL_WIDTH)//2), pygame.mouse.get_pos()[1]-self.scroll_y)
                    pygame.draw.rect(self.virtual_screen, COLOR_SURFACE_HOVER if opt_rect.collidepoint(m_pos_adj) else COLOR_SURFACE, opt_rect)
                    pygame.draw.rect(self.virtual_screen, COLOR_BORDER, opt_rect, 1)
                    ot = self.font_ui.render(opt, True, COLOR_TEXT)
                    self.virtual_screen.blit(ot, ot.get_rect(center=opt_rect.center))

    def draw_maze(self):
        if not ("Generating" in self.status_text):
            for r in range(self.maze.rows):
                for c in range(self.maze.cols):
                    val = self.maze.visited[r][c]
                    if val > 0:
                        cx, cy = int(self.x_offset + c * self.cell_size + self.cell_size/2), int(self.y_offset + r * self.cell_size + self.cell_size/2)
                        pygame.draw.circle(self.virtual_screen, COLOR_PATH if val == 1 else COLOR_DEADEND, (cx, cy), int(self.cell_size * 0.35))
        for r in range(self.maze.rows + 1):
            for c in range(self.maze.cols):
                if self.maze.north_wall[r][c] == 1:
                    pygame.draw.line(self.virtual_screen, COLOR_WALL, (self.x_offset + c * self.cell_size, self.y_offset + r * self.cell_size), (self.x_offset + (c + 1) * self.cell_size, self.y_offset + r * self.cell_size), 2)
        for r in range(self.maze.rows):
            for c in range(self.maze.cols + 1):
                if self.maze.east_wall[r][c] == 1:
                    pygame.draw.line(self.virtual_screen, COLOR_WALL, (self.x_offset + c * self.cell_size, self.y_offset + r * self.cell_size), (self.x_offset + c * self.cell_size, self.y_offset + (r + 1) * self.cell_size), 2)
        if self.maze.start_cell: self.draw_emoji(self.maze.start_cell[0], self.maze.start_cell[1], "🐁")
        if self.maze.end_cell: self.draw_emoji(self.maze.end_cell[0], self.maze.end_cell[1], "🧀")

    def draw_emoji(self, r, c, emoji):
        cx, cy = int(self.x_offset + c * self.cell_size + self.cell_size / 2), int(self.y_offset + r * self.cell_size + self.cell_size / 2)
        s = self.font_emoji.render(emoji, True, COLOR_TEXT)
        sz = int(self.cell_size * 0.7)
        if sz > 0: s = pygame.transform.scale(s, (sz, sz))
        self.virtual_screen.blit(s, s.get_rect(center=(cx, cy)))

    def draw_algo_state(self):
        if not self.algo_state: return
        tag, path = self.algo_state[0], (self.algo_state[2] if self.algo_state[0] in ["visit", "backtrack"] else (self.algo_state[1] if self.algo_state[0] == "step" else []))
        for r, c in path:
            cx, cy = int(self.x_offset + c * self.cell_size + self.cell_size / 2), int(self.y_offset + r * self.cell_size + self.cell_size / 2)
            pygame.draw.circle(self.virtual_screen, COLOR_PATH, (cx, cy), int(self.cell_size * 0.25))
        if path:
            r, c = path[-1]
            cx, cy = int(self.x_offset + c * self.cell_size + self.cell_size / 2), int(self.y_offset + r * self.cell_size + self.cell_size / 2)
            pygame.draw.circle(self.virtual_screen, COLOR_GEN_DOT if "Generating" in self.status_text else COLOR_TEXT, (cx, cy), int(self.cell_size * 0.4), 3)

    def handle_event(self, event):
        win_off_x = max(0, (self.win_w - VIRTUAL_WIDTH) // 2)
        pos = list(pygame.mouse.get_pos())
        pos[0] -= win_off_x; pos[1] -= self.scroll_y
        for el in self.elements: el.hovered = el.rect.collidepoint(pos)
        if event.type == pygame.MOUSEBUTTONDOWN:
            clicked_any = False
            for el in self.elements:
                if isinstance(el, Dropdown) and el.expanded:
                    for i in range(len(el.options)):
                        opt_rect = pygame.Rect(el.rect.x, el.rect.bottom + i * 35, el.rect.w, 35)
                        if opt_rect.collidepoint(pos):
                            el.curr_idx = i; el.expanded = False; clicked_any = True
