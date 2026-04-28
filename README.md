# Maze Generator and Solver

This project is a Python-based interactive tool for generating and solving rectangular mazes using various algorithms. It was developed as part of the Computer Graphics Assignment 1.

## Features

- **Dynamic Maze Generation**: Watch the maze being "eaten" through a grid in real-time.
- **Multiple Algorithms**:
  - **Generation**: Depth-First Search (DFS) and Breadth-First Search (BFS).
  - **Solving**: Backtracking and Wall-Follower (Right-Hand Rule).
- **Interactive Controls**: Adjust generation/solving speed, choose start/end points, and toggle challenge modes.
- **Challenge Mode**: Option to create cycles in the maze (1 in 20 chance to remove an extra wall), which can defeat the simple wall-follower algorithm.

## How it Works

### Representation
The maze is represented by a grid of cells of size $R \times C$. The integrity of the walls is maintained using two primary data structures:
- `north_wall[R][C]`: Tracks horizontal walls.
- `east_wall[R][C]`: Tracks vertical walls.

A value of `1` indicates a solid wall, while `0` indicates the wall has been removed.

### Generation Logic
The default generator uses a **Stack-based DFS** algorithm (the "mouse"):
1. Starts at a random cell.
2. Checks for unvisited neighbors.
3. Randomly chooses one neighbor, "eats" through the connecting wall, and pushes the location onto a stack.
4. If trapped in a dead end, it backtracks by popping the stack until it finds a cell with unvisited neighbors.
5. The process continues until the stack is empty, ensuring every cell is connected by a unique path.

### Solving Logic
- **Backtracking**: The solver uses a stack to find the path. It moves to a random adjacent open cell, marking it with a **red dot**. If it hits a dead end, it marks the cell **blue** and backtracks.
- **Wall-Follower**: A "shoulder-to-the-wall" approach that always keeps the right hand on the wall. This works for tree-like mazes but can fail if cycles are present.

## Running the Application

### Prerequisites
- Python 3.12+
- Pygame

### Installation
1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install pygame
   ```

### Execution
Run the main application script:
```bash
python3 maze_app.py
```

## Challenge Mode
In the "Challenge Mode", the generator occasionally removes an extra wall (approx. 5% of the time). This creates cycles in the graph, making the maze no longer a simple tree. This is designed to test the robustness of the solvers, as cycles can trap the wall-follower algorithm in a loop if the start/end points are in the interior.

---
*Developed as part of CG_ Assignment 1 - Building and Running Mazes.*
