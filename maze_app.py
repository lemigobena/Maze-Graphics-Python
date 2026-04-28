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

