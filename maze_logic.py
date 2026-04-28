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

    def get_valid_moves(self, r, c):
        moves = []
        if r > 0 and self.north_wall[r][c] == 0:
            moves.append((r - 1, c, Direction.NORTH))
        if r < self.rows - 1 and self.north_wall[r + 1][c] == 0:
            moves.append((r + 1, c, Direction.SOUTH))
        if c > 0 and self.east_wall[r][c] == 0:
            moves.append((r, c - 1, Direction.WEST))
        if c < self.cols - 1 and self.east_wall[r][c + 1] == 0:
            moves.append((r, c + 1, Direction.EAST))
        return moves

    def solve_backtracking(self):
        self.reset_visited()
        start_r, start_c = self.start_cell
        stack = [(start_r, start_c)]
        self.visited[start_r][start_c] = 1
        
        while stack:
            curr_r, curr_c = stack[-1]
            
            if (curr_r, curr_c) == self.end_cell:
                yield ("solved", list(stack))
                return

            yield ("step", list(stack), self.visited)

            moves = self.get_valid_moves(curr_r, curr_c)
            unvisited_moves = [m for m in moves if self.visited[m[0]][m[1]] == 0]

            if unvisited_moves:
                next_r, next_c, _ = random.choice(unvisited_moves)
                self.visited[next_r][next_c] = 1
                stack.append((next_r, next_c))
            else:
                self.visited[curr_r][curr_c] = 2  # Dead end
                stack.pop()
        
        yield ("failed", [])

    def solve_wall_follower(self):
        # Direction mapping for turning
        # 0:N, 1:E, 2:S, 3:W
        dir_vectors = {
            Direction.NORTH: (-1, 0),
            Direction.EAST: (0, 1),
            Direction.SOUTH: (1, 0),
            Direction.WEST: (0, -1)
        }
        dir_order = [Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST]
        
        curr_r, curr_c = self.start_cell
        curr_dir_idx = 1 # Start facing East
        
        self.reset_visited()
        path = [(curr_r, curr_c)]
        self.visited[curr_r][curr_c] = 1
        
        max_steps = self.rows * self.cols * 10
        steps = 0
        
        while steps < max_steps:
            if (curr_r, curr_c) == self.end_cell:
                yield ("solved", list(path))
                return
            
            yield ("step", list(path), self.visited)
            
            # Right hand rule priorities: Turn Right, Straight, Turn Left, Backwards
            # currentDir: idx
            # right: (idx + 1) % 4
            # straight: idx
            # left: (idx + 3) % 4
            # back: (idx + 2) % 4
            
            priorities = [
                (curr_dir_idx + 1) % 4, # Right
                curr_dir_idx,           # Straight
                (curr_dir_idx + 3) % 4, # Left
                (curr_dir_idx + 2) % 4  # Back
            ]
            
            moved = False
            for p_idx in priorities:
                target_dir = dir_order[p_idx]
                # Check if we can move in target_dir
                can_move = False
                if target_dir == Direction.NORTH and curr_r > 0 and self.north_wall[curr_r][curr_c] == 0: can_move = True
                if target_dir == Direction.SOUTH and curr_r < self.rows - 1 and self.north_wall[curr_r + 1][curr_c] == 0: can_move = True
                if target_dir == Direction.WEST and curr_c > 0 and self.east_wall[curr_r][curr_c] == 0: can_move = True
                if target_dir == Direction.EAST and curr_c < self.cols - 1 and self.east_wall[curr_r][curr_c + 1] == 0: can_move = True
                
                if can_move:
                    dr, dc = dir_vectors[target_dir]
                    new_r = curr_r + dr
                    new_c = curr_c + dc
                    
                    # If we move to an already visited cell, it's retracing
                    if self.visited[new_r][new_c] >= 1:
                        self.visited[curr_r][curr_c] = 2 # Mark the cell we are leaving as retraced
                        self.visited[new_r][new_c] = 2 # Mark the destination as retraced
                    else:
                        self.visited[new_r][new_c] = 1
                    
                    curr_r, curr_c = new_r, new_c
                    curr_dir_idx = p_idx
                    path.append((curr_r, curr_c))
                    moved = True
                    break
            
            if not moved:
                break
            steps += 1
            
        if steps >= max_steps:
            yield ("loop", list(path))
        else:
            yield ("failed", list(path))
