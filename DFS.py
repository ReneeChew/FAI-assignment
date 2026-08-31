"""
====================================================================
MISSIONARIES & CANNIBALS - DEPTH-FIRST SEARCH (DFS)
====================================================================
Name: [INSERT YOUR NAME]
Matric No: [INSERT YOUR MATRIC NO]
Algorithm: Depth-First Search (Uninformed Search)
Category: Uninformed Search
Problem: Missionaries & Cannibals

Course: Artificial Intelligence Assignment
====================================================================
"""

import time
import sys

class MissionariesCannibalsDFS:
    """
    A class to solve the Missionaries & Cannibals problem
    using Depth-First Search (DFS) algorithm
    """
    
    def __init__(self, total_missionaries=3, total_cannibals=3, boat_capacity=2):
        """
        Initialize the problem
        
        Args:
            total_missionaries: Number of missionaries
            total_cannibals: Number of cannibals
            boat_capacity: Maximum people per boat trip
        """
        self.total_m = total_missionaries
        self.total_c = total_cannibals
        self.boat_capacity = boat_capacity
        self.start_state = (total_missionaries, total_cannibals, "L")
        self.goal_state = (0, 0, "R")
        self.nodes_explored = 0
        self.max_frontier = 0
        self.max_depth_reached = 0
        self.solution_path = []
        self.solution_moves = []
        self.execution_time = 0
        self.cost = 0
        
    def is_valid(self, state):
        """
        Check if a state is valid
        
        Args:
            state: Tuple (missionaries_left, cannibals_left, boat_position)
            
        Returns:
            bool: True if valid, False otherwise
        """
        m_left, c_left, boat = state
        m_right = self.total_m - m_left
        c_right = self.total_c - c_left
        
        # Check number bounds
        if not (0 <= m_left <= self.total_m and 0 <= c_left <= self.total_c):
            return False
            
        # Check if missionaries are eaten on left bank
        if m_left > 0 and m_left < c_left:
            return False
            
        # Check if missionaries are eaten on right bank
        if m_right > 0 and m_right < c_right:
            return False
            
        return True
    
    def get_possible_moves(self, boat):
        """
        Generate all possible move combinations based on boat capacity
        
        Args:
            boat: Current boat position ("L" or "R")
            
        Returns:
            list: List of (missionaries, cannibals) move combinations
        """
        moves = []
        for m in range(self.boat_capacity + 1):
            for c in range(self.boat_capacity + 1 - m):
                if m + c >= 1 and m + c <= self.boat_capacity:
                    moves.append((m, c))
        return moves
    
    def get_successors(self, state):
        """
        Generate all valid successor states from the current state
        
        Args:
            state: Current state
            
        Returns:
            list: List of successor states with move information
        """
        m_left, c_left, boat = state
        successors = []
        
        moves = self.get_possible_moves(boat)
        
        for m_move, c_move in moves:
            if boat == "L":  # Boat at left -> move to right
                new_m = m_left - m_move
                new_c = c_left - c_move
                new_boat = "R"
                direction = "LEFT->RIGHT"
            else:  # Boat at right -> move to left
                new_m = m_left + m_move
                new_c = c_left + c_move
                new_boat = "L"
                direction = "RIGHT->LEFT"
                
            new_state = (new_m, new_c, new_boat)
            
            if self.is_valid(new_state):
                move_info = {
                    'from': state,
                    'to': new_state,
                    'm_move': m_move,
                    'c_move': c_move,
                    'direction': direction
                }
                successors.append((new_state, move_info))
                
        return successors
    
    def dfs(self, current_state, goal_state, visited, path, moves_path, depth_limit=100):
        """
        Recursive DFS implementation with backtracking
        """
        self.nodes_explored += 1
        
        # Update max frontier (number of states in visited set)
        if len(visited) > self.max_frontier:
            self.max_frontier = len(visited)
        
        if len(path) > self.max_depth_reached:
            self.max_depth_reached = len(path)
        
        if current_state == goal_state:
            return path, moves_path
        
        if len(path) >= depth_limit:
            return None
        
        visited.add(current_state)
        
        for next_state, move_info in self.get_successors(current_state):
            if next_state not in visited:
                result = self.dfs(
                    next_state, 
                    goal_state, 
                    visited, 
                    path + [next_state], 
                    moves_path + [move_info],
                    depth_limit
                )
                if result is not None:
                    return result
        
        visited.remove(current_state)
        return None
    
    def solve(self, depth_limit=100):
        """
        Solve the Missionaries & Cannibals problem using DFS
        """
        start_time = time.time()
        
        visited = set()
        path = [self.start_state]
        moves_path = []
        
        result = self.dfs(
            self.start_state, 
            self.goal_state, 
            visited, 
            path, 
            moves_path, 
            depth_limit
        )
        
        self.execution_time = (time.time() - start_time) * 1000  # Convert to milliseconds
        
        if result is not None:
            self.solution_path = result[0]
            self.solution_moves = result[1]
            self.cost = len(result[0]) - 1
            return {
                'success': True,
                'path': result[0],
                'moves': result[1],
                'nodes_explored': self.nodes_explored,
                'max_frontier': self.max_frontier,
                'max_depth': self.max_depth_reached,
                'execution_time': self.execution_time,
                'path_length': len(result[0]) - 1,
                'cost': len(result[0]) - 1
            }
        else:
            return {
                'success': False,
                'nodes_explored': self.nodes_explored,
                'max_frontier': self.max_frontier,
                'max_depth': self.max_depth_reached,
                'execution_time': self.execution_time
            }
    
    def print_solution_detailed(self, result, test_id, description):
        """
        Print the solution in the required detailed format for all test cases
        """
        print("\n" + "="*70)
        print(f"Test Case {test_id}: {description}")
        print("="*70)
        
        if not result['success']:
            print("\n" + "="*70)
            print("DFS FAILED TO FIND A SOLUTION")
            print("="*70)
            print(f"Nodes expanded: {result['nodes_explored']}")
            print(f"Max frontier: {result['max_frontier']}")
            print(f"Time: {result['execution_time']:.6f} ms")
            return
        
        print(f"\nTest {test_id}: {self.total_m} missionaries, {self.total_c} cannibals on left, boat capacity {self.boat_capacity}")
        print(f"Total: {self.total_m}M, {self.total_c}C | Boat Capacity: {self.boat_capacity}")
        print(f"Start: {self.start_state} -> Goal: {self.goal_state}")
        print("-"*70)
        print("Solution found!")
        print(f"Steps    : {result['path_length']}")
        print(f"Cost     : {result['cost']}")
        print(f"Nodes expanded: {result['nodes_explored']}")
        print(f"Max frontier : {result['max_frontier']}")
        print(f"Time    : {result['execution_time']:.6f} ms")
        print("\nMissionaries and Cannibals solution:")
        print("(CannibalLeft, MissionaryLeft, Boat, CannibalRight, MissionaryRight)")
        
        for i, state in enumerate(result['path']):
            m_left, c_left, boat = state
            m_right = self.total_m - m_left
            c_right = self.total_c - c_left
            boat_display = "left" if boat == "L" else "right"
            print(f"({c_left}, {m_left}, {boat_display}, {c_right}, {m_right})")
        
        print("="*70)


# ================================================================
# TEST CASES (10 UNIQUE CONFIGURATIONS - NO DUPLICATES)
# ================================================================

TEST_CASES = [
    {
        "id": 1,
        "total_m": 3,
        "total_c": 3,
        "boat_capacity": 2,
        "start_state": (3, 3, "L"),
        "goal_state": (0, 0, "R"),
        "description": "3 missionaries and 3 cannibals on the left bank with boat capacity 2"
    },
    {
        "id": 2,
        "total_m": 4,
        "total_c": 4,
        "boat_capacity": 3,
        "start_state": (4, 4, "L"),
        "goal_state": (0, 0, "R"),
        "description": "4 missionaries and 4 cannibals on the left bank with boat capacity 3"
    },
    {
        "id": 3,
        "total_m": 3,
        "total_c": 2,
        "boat_capacity": 2,
        "start_state": (3, 2, "L"),
        "goal_state": (0, 0, "R"),
        "description": "3 missionaries and 2 cannibals on the left bank with boat capacity 2"
    },
    {
        "id": 4,
        "total_m": 2,
        "total_c": 2,
        "boat_capacity": 2,
        "start_state": (2, 2, "L"),
        "goal_state": (0, 0, "R"),
        "description": "2 missionaries and 2 cannibals on the left bank with boat capacity 2"
    },
    {
        "id": 5,
        "total_m": 3,
        "total_c": 3,
        "boat_capacity": 3,
        "start_state": (3, 3, "L"),
        "goal_state": (0, 0, "R"),
        "description": "3 missionaries and 3 cannibals on the left bank with boat capacity 3"
    },
    {
        "id": 6,
        "total_m": 2,
        "total_c": 2,
        "boat_capacity": 3,
        "start_state": (2, 2, "L"),
        "goal_state": (0, 0, "R"),
        "description": "2 missionaries and 2 cannibals on the left bank with boat capacity 3"
    },
    {
        "id": 7,
        "total_m": 3,
        "total_c": 3,
        "boat_capacity": 2,
        "start_state": (1, 1, "L"),
        "goal_state": (0, 0, "R"),
        "description": "1 missionary and 1 cannibal on the left bank with boat capacity 2"
    },
    {
        "id": 8,
        "total_m": 4,
        "total_c": 3,
        "boat_capacity": 2,
        "start_state": (4, 3, "L"),
        "goal_state": (0, 0, "R"),
        "description": "4 missionaries and 3 cannibals on the left bank with boat capacity 2"
    },
    {
        "id": 9,
        "total_m": 4,
        "total_c": 4,
        "boat_capacity": 2,
        "start_state": (4, 4, "L"),
        "goal_state": (0, 0, "R"),
        "description": "4 missionaries and 4 cannibals on the left bank with boat capacity 2"
    },
    {
        "id": 10,
        "total_m": 5,
        "total_c": 5,
        "boat_capacity": 2,
        "start_state": (5, 5, "L"),
        "goal_state": (0, 0, "R"),
        "description": "5 missionaries and 5 cannibals on the left bank with boat capacity 2"
    }
]


# ================================================================
# MAIN FUNCTION - RUN ALL TEST CASES
# ================================================================

def main():
    """
    Main program function - runs all 10 test cases
    """
    print("="*70)
    print("  MISSIONARIES & CANNIBALS - DEPTH-FIRST SEARCH (DFS)")
    print("  10 TEST CASES EXPERIMENT")
    print("="*70)
    
    results = []
    
    for test_case in TEST_CASES:
        # Initialize solver with test case parameters
        solver = MissionariesCannibalsDFS(
            total_missionaries=test_case['total_m'],
            total_cannibals=test_case['total_c'],
            boat_capacity=test_case['boat_capacity']
        )
        
        # Set start and goal states
        solver.start_state = test_case['start_state']
        solver.goal_state = test_case['goal_state']
        solver.nodes_explored = 0
        solver.max_frontier = 0
        solver.max_depth_reached = 0
        
        # Solve
        result = solver.solve(depth_limit=100)
        
        # Store result
        result['test_id'] = test_case['id']
        result['description'] = test_case['description']
        result['total_m'] = test_case['total_m']
        result['total_c'] = test_case['total_c']
        result['boat_capacity'] = test_case['boat_capacity']
        results.append(result)
        
        # Print detailed solution with ALL steps
        solver.print_solution_detailed(
            result, 
            test_case['id'], 
            test_case['description']
        )
    
    # ============================================================
    # SUMMARY TABLE - EXACTLY LIKE THE IMAGE
    # ============================================================
    print("\n" + "="*70)
    print("EXPERIMENT SUMMARY")
    print("="*70)
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    print("\n" + "-"*70)
    print("INDIVIDUAL RESULTS:")
    print("-"*70)
    print(f"{'ID':<4} {'M':<4} {'C':<4} {'Cap':<6} {'Success':<10} {'Steps':<8} {'Nodes':<10} {'Time (ms)':<12}")
    print("-"*70)
    
    for r in results:
        status = "True" if r['success'] else "False"
        steps = str(r['path_length']) if r['success'] else "-"
        nodes = str(r['nodes_explored'])
        time_ms = f"{r['execution_time']:.4f}"
        print(f"{r['test_id']:<4} {r['total_m']:<4} {r['total_c']:<4} {r['boat_capacity']:<6} "
              f"{status:<10} {steps:<8} {nodes:<10} {time_ms:<12}")
    
    print("-"*70)
    
    # Overall Summary
    print("\n" + "="*70)
    print("OVERALL SUMMARY")
    print("="*70)
    print(f"Total tests    : {len(results)}")
    print(f"Solved         : {len(successful)}")
    print(f"Failed         : {len(failed)}")
    print(f"Success rate   : {len(successful)/len(results)*100:.2f}%")
    
    if successful:
        avg_steps = sum(r['path_length'] for r in successful) / len(successful)
        avg_nodes = sum(r['nodes_explored'] for r in successful) / len(successful)
        avg_time = sum(r['execution_time'] for r in successful) / len(successful)
        avg_frontier = sum(r['max_frontier'] for r in successful) / len(successful)
        
        print("\n" + "-"*70)
        print("AVERAGE METRICS (successful only):")
        print("-"*70)
        print(f"Average steps      : {avg_steps:.2f}")
        print(f"Minimum steps      : {min(r['path_length'] for r in successful)}")
        print(f"Maximum steps      : {max(r['path_length'] for r in successful)}")
        print(f"Average nodes      : {avg_nodes:.2f}")
        print(f"Minimum nodes      : {min(r['nodes_explored'] for r in successful)}")
        print(f"Maximum nodes      : {max(r['nodes_explored'] for r in successful)}")
        print(f"Average frontier   : {avg_frontier:.2f}")
        print(f"Average time       : {avg_time:.4f} ms")
        print(f"Minimum time       : {min(r['execution_time'] for r in successful):.4f} ms")
        print(f"Maximum time       : {max(r['execution_time'] for r in successful):.4f} ms")
    
    print("\n" + "="*70)
    print("PROGRAM COMPLETED")
    print("="*70)
    
    return results


# Run the program
if __name__ == "__main__":
    results = main()
