*This project has been created as part of the 42 curriculum by sabo-gla.*

## Description
This project simulates an autonomous drone routing network. The goal is to efficiently navigate a fleet of drones from a starting hub to an end hub while respecting strict network constraints such as zone capacities, connection limits, and varying movement costs based on zone types (normal, restricted, priority, blocked).

## Instructions
To run the project, ensure you have Python 3.10+ installed.
1. Run `make install` to install linter dependencies.
2. Run `make run` to execute the simulation using `map.txt`.
3. Run `make debug` to debug.
4. Run `make lint` to check for type safety and code quality.
5. Run `make clean` to remove cache files.

## Algorithm Strategy
The routing engine uses a Breadth-First Search (BFS) algorithm to dynamically find the shortest path from each drone's current location to the target. The algorithm evaluates path availability turn-by-turn, ensuring drones respect `max_drones` and `max_link_capacity` limits. If a node is marked as `blocked`, the algorithm ignores it completely.


## Test commands:

# easy maps:
- make run MAP=maps/easy/01_linear_path.txt

- make run MAP=maps/easy/02_simple_fork.txt

- make run MAP=maps/easy/03_basic_capacity.txt

# medium maps:
- make run MAP=maps/medium/01_dead_end_trap.txt

- make run MAP=maps/medium/02_circular_loop.txt 

- make run MAP=maps/medium/03_priority_puzzle.txt

# hard maps:
- make run MAP=maps/hard/01_maze_nightmare.txt

- make run MAP=maps/hard/02_capacity_hell.txt

- make run MAP=maps/hard/03_ultimate_challenge.txt


## Resources
- Python `collections.deque` documentation (for BFS implementation)
- PEP 8 Style Guide
- YouTube videos and Tutorials
- AI Assistance: AI was used as a tutor to help understanding the project and BFS algorithm, clarify python circular imports, find the colors for the terminal output, understand the TKinter and help with the maths and optimize the readme.

