import random
from enum import Enum

class Direction(Enum):
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3

class Maze:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        # Walls: 1 = intact, 0 = missing
        self.north_wall = [[1 for _ in range(cols)] for _ in range(rows + 1)]
        self.east_wall = [[1 for _ in range(cols + 1)] for _ in range(rows)]
        self.visited = [[0 for _ in range(cols)] for _ in range(rows)]
        self.start_cell = (0, 0)
        self.end_cell = (rows - 1, cols - 1)

    def reset_visited(self):
        self.visited = [[0 for _ in range(self.cols)] for _ in range(self.rows)]

    def get_unvisited_neighbors(self, r, c):
        neighbors = []
        if r > 0 and self.visited[r - 1][c] == 0:
            neighbors.append((r - 1, c, Direction.NORTH))
        if r < self.rows - 1 and self.visited[r + 1][c] == 0:
            neighbors.append((r + 1, c, Direction.SOUTH))
        if c > 0 and self.visited[r][c - 1] == 0:
            neighbors.append((r, c - 1, Direction.WEST))
        if c < self.cols - 1 and self.visited[r][c + 1] == 0:
            neighbors.append((r, c + 1, Direction.EAST))
        return neighbors

    def remove_wall(self, r, c, direction):
        if direction == Direction.NORTH:
            self.north_wall[r][c] = 0
        elif direction == Direction.SOUTH:
            self.north_wall[r + 1][c] = 0
        elif direction == Direction.WEST:
            self.east_wall[r][c] = 0
        elif direction == Direction.EAST:
            self.east_wall[r][c + 1] = 0

    def generate_dfs(self, challenge_mode=False):
        self.reset_visited()
        curr_r = random.randint(0, self.rows - 1)
        curr_c = random.randint(0, self.cols - 1)
        self.visited[curr_r][curr_c] = 1
        stack = [(curr_r, curr_c)]
        
        yield ("start", (curr_r, curr_c))

        while stack:
            curr_r, curr_c = stack[-1]
            neighbors = self.get_unvisited_neighbors(curr_r, curr_c)
            
            if neighbors:
                next_r, next_c, direction = random.choice(neighbors)
                self.remove_wall(curr_r, curr_c, direction)
                self.visited[next_r][next_c] = 1
                stack.append((next_r, next_c))
                
                if challenge_mode and random.random() < 0.05:
                    rand_dir = random.choice(list(Direction))
                    self.remove_wall(curr_r, curr_c, rand_dir)
                
                yield ("visit", (next_r, next_c), list(stack))
            else:
                stack.pop()
                yield ("backtrack", (curr_r, curr_c), list(stack))

    def generate_bfs(self, challenge_mode=False):
        self.reset_visited()
        curr_r = random.randint(0, self.rows - 1)
        curr_c = random.randint(0, self.cols - 1)
        self.visited[curr_r][curr_c] = 1
        queue = [(curr_r, curr_c)]
        
        yield ("start", (curr_r, curr_c))

        while queue:
            curr_r, curr_c = queue[0]
            neighbors = self.get_unvisited_neighbors(curr_r, curr_c)
            
            if neighbors:
                next_r, next_c, direction = random.choice(neighbors)
                self.remove_wall(curr_r, curr_c, direction)
                self.visited[next_r][next_c] = 1
                queue.append((next_r, next_c))
                
                if challenge_mode and random.random() < 0.05:
                    rand_dir = random.choice(list(Direction))
                    # Avoid breaking boundaries
                    if rand_dir == Direction.NORTH and curr_r > 0: self.remove_wall(curr_r, curr_c, rand_dir)
                    if rand_dir == Direction.SOUTH and curr_r < self.rows - 1: self.remove_wall(curr_r, curr_c, rand_dir)
                    if rand_dir == Direction.WEST and curr_c > 0: self.remove_wall(curr_r, curr_c, rand_dir)
                    if rand_dir == Direction.EAST and curr_c < self.cols - 1: self.remove_wall(curr_r, curr_c, rand_dir)

                yield ("visit", (next_r, next_c), list(queue))
            else:
                queue.pop(0)
                yield ("backtrack", (curr_r, curr_c), list(queue))

