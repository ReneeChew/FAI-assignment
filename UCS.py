"""
AMCS2104 - Fundamentals of Artificial Intelligence
Assignment: Missionaries and Cannibals Problem
Algorithm: Uniform-Cost Search (UCS)
Student Name: [YOUR NAME]
Student ID: [YOUR ID]
"""

import heapq
import time

class Node:
    """Represents a node in the search tree"""
    def __init__(self, state, parent=None, action=None, cost=0, depth=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.cost = cost
        self.depth = depth
    
    def __lt__(self, other):
        return self.cost < other.cost
    
    def get_path(self):
        """Reconstruct the solution path from start to this node"""
        path = []
        node = self
        while node:
            path.append({
                'state': node.state,
                'action': node.action,
                'cost': node.cost,
                'depth': node.depth
            })
            node = node.parent
        path.reverse()
        return path


class MissionariesCannibalsUCS:
    """UCS Solver for Missionaries and Cannibals Problem"""
    
    def __init__(self, total_m, total_c, boat_capacity, start_state, goal_state=(0, 0, "R")):
        self.total_m = total_m
        self.total_c = total_c
        self.boat_capacity = boat_capacity
        self.start_state = start_state
        self.goal_state = goal_state
        
        # Statistics
        self.nodes_expanded = 0
        self.max_frontier = 0
        self.execution_time = 0
        
        # Store path for failed cases
        self.explored_path = []
        self.last_state = None
        self.last_action = None
    
    def is_valid(self, state):
        """Check if a state is valid (cannibals never outnumber missionaries)"""
        m, c, boat = state
        
        # Bounds check
        if m < 0 or c < 0 or m > self.total_m or c > self.total_c:
            return False
        
        # Left bank: cannibals cannot outnumber missionaries
        if m > 0 and c > m:
            return False
        
        # Right bank: cannibals cannot outnumber missionaries
        m_right = self.total_m - m
        c_right = self.total_c - c
        if m_right > 0 and c_right > m_right:
            return False
        
        return True
    
    def get_successors(self, state):
        """Generate all valid successor states"""
        m, c, boat = state
        successors = []
        
        # Generate all possible boat loads (up to boat_capacity)
        boat_loads = []
        for m_load in range(self.boat_capacity + 1):
            for c_load in range(self.boat_capacity + 1 - m_load):
                if m_load + c_load > 0 and m_load + c_load <= self.boat_capacity:
                    boat_loads.append((m_load, c_load))
        
        for m_load, c_load in boat_loads:
            if boat == "L":
                new_m, new_c = m - m_load, c - c_load
                new_boat = "R"
                
                # Check if enough people on left bank
                if m_load > m or c_load > c:
                    continue
            else:  # boat == "R"
                new_m, new_c = m + m_load, c + c_load
                new_boat = "L"
                
                # Check if enough people on right bank
                m_right = self.total_m - m
                c_right = self.total_c - c
                if m_load > m_right or c_load > c_right:
                    continue
            
            new_state = (new_m, new_c, new_boat)
            
            if self.is_valid(new_state):
                action = f"Move {m_load}M, {c_load}C"
                successors.append((new_state, action))
        
        return successors
    
    def step_cost(self, current_state, next_state):
        """Cost function: 1 per boat trip"""
        return 1
    
    def solve(self):
        """Main UCS algorithm"""
        start_time = time.time()
        
        # Initialize
        start_node = Node(self.start_state, cost=0, depth=0)
        frontier = [(0, start_node)]  # Priority queue: (cost, node)
        explored = set()              # Explored states
        best_cost = {self.start_state: 0}  # Best cost to reach each state
        
        self.nodes_expanded = 0
        self.max_frontier = 1
        self.explored_path = []  # Reset for each test
        
        while frontier:
            self.max_frontier = max(self.max_frontier, len(frontier))
            
            # Pop node with lowest cost
            current_cost, current_node = heapq.heappop(frontier)
            current_state = current_node.state
            
            # Skip if already explored
            if current_state in explored:
                continue
            
            # Mark as explored
            explored.add(current_state)
            self.nodes_expanded += 1
            
            # Store in explored path
            self.explored_path.append({
                'state': current_state,
                'action': current_node.action,
                'cost': current_cost,
                'depth': current_node.depth
            })
            
            self.last_state = current_state
            self.last_action = current_node.action
            
            # Check for goal
            if current_state == self.goal_state:
                self.execution_time = time.time() - start_time
                return {
                    'success': True,
                    'path': current_node.get_path(),
                    'total_cost': current_node.cost,
                    'steps': current_node.depth,
                    'nodes_expanded': self.nodes_expanded,
                    'max_frontier': self.max_frontier,
                    'time': self.execution_time,
                    'explored_path': None,
                    'last_state': None
                }
            
            # Generate successors
            for next_state, action in self.get_successors(current_state):
                new_cost = current_cost + self.step_cost(current_state, next_state)
                new_depth = current_node.depth + 1
                
                if next_state not in explored:
                    if next_state not in best_cost or new_cost < best_cost[next_state]:
                        best_cost[next_state] = new_cost
                        new_node = Node(
                            state=next_state,
                            parent=current_node,
                            action=action,
                            cost=new_cost,
                            depth=new_depth
                        )
                        heapq.heappush(frontier, (new_cost, new_node))
        
        # No solution found
        self.execution_time = time.time() - start_time
        return {
            'success': False,
            'nodes_expanded': self.nodes_expanded,
            'max_frontier': self.max_frontier,
            'time': self.execution_time,
            'explored_path': self.explored_path,
            'last_state': self.last_state,
            'last_action': self.last_action
        }


def convert_boat(boat):
    """Convert 'L' to 'left' and 'R' to 'right'"""
    if boat == "L":
        return "left"
    else:
        return "right"


def print_solution_path(result, total_m, total_c):
    """Print the solution path"""
    if not result['success']:
        return
    
    path = result['path']
    
    print("\nMissionaries and Cannibals solution:")
    print("CannibalLeft, MissionaryLeft, Boat, CannibalRight, MissionaryRight")
    
    for item in path:
        m, c, boat = item['state']
        m_right = total_m - m
        c_right = total_c - c
        boat_word = convert_boat(boat)
        
        print(f"( {c} , {m} , {boat_word} , {c_right} , {m_right} )")


def print_failed_path(result, total_m, total_c):
    """Print the path until stuck (like the image format)"""
    if result['success']:
        return
    
    explored_path = result['explored_path']
    if not explored_path:
        print("   No states explored")
        return
    
    print("\nMissionaries and Cannibals - path followed until stuck:")
    print("CannibalLeft, MissionaryLeft, Boat, CannibalRight, MissionaryRight")
    
    for i, item in enumerate(explored_path):
        m, c, boat = item['state']
        m_right = total_m - m
        c_right = total_c - c
        boat_word = convert_boat(boat)
        
        print(f"( {c} , {m} , {boat_word} , {c_right} , {m_right} )")
    
    # Show stuck state
    last_state = result['last_state']
    if last_state:
        m, c, boat = last_state
        m_right = total_m - m
        c_right = total_c - c
        boat_word = convert_boat(boat)
        
        print(f"\nStuck at state: ({m}, {c}, '{boat}') | Left = {m}M,{c}C | Right = {m_right}M,{c_right}C | Boat = {boat_word.upper()}")


def print_results_table(results):
    """Print results in the exact format from the image"""
    print("\n" + "=" * 100)
    print("OVERALL SUMMARY")
    print("=" * 100)
    
    # Header
    print(f"{'Test':<6} {'M':<4} {'C':<4} {'Cap':<6} {'Start':<13} {'Success':<9} {'Iter':<7} {'Moves':<7} {'Time (ms)':<12}")
    print("-" * 100)
    
    # Rows
    for r in results:
        test = r['test']
        m = r['total_m']
        c = r['total_c']
        cap = r['capacity']
        start = str(r['start'])
        success = "True" if r['success'] else "False"
        nodes = r['nodes']
        steps = r['steps'] if r['success'] else 1
        time_ms = r['time'] * 1000
        
        print(f"{test:<6} {m:<4} {c:<4} {cap:<5} {start:<14} {success:<9} {nodes:<7} {steps:<7} {time_ms:<12.4f}")
    
    print("=" * 100)
    
    # Summary statistics
    total_tests = len(results)
    solved = sum(1 for r in results if r['success'])
    failed = total_tests - solved
    success_rate = (solved / total_tests) * 100 if total_tests > 0 else 0
    
    print(f"\nTotal tests : {total_tests}")
    print(f"Solved    : {solved}")
    print(f"Failed    : {failed}")
    print(f"Success rate : {success_rate:.2f}%")
    
    successful = [r for r in results if r['success']]
    if successful:
        avg_steps = sum(r['steps'] for r in successful) / len(successful)
        avg_nodes = sum(r['nodes'] for r in successful) / len(successful)
        avg_time = sum(r['time'] for r in successful) / len(successful)
        
        print(f"\nAverage steps  : {avg_steps:.2f}")
        print(f"Average nodes  : {avg_nodes:.2f}")
        print(f"Average time   : {avg_time * 1000:.4f}ms")
    
    print("=" * 100)


def run_test_cases():
    """Run UCS on 10 test cases"""
    GOAL_STATE = (0, 0, "R")
    
    test_cases = [
        (3, 3, 2, (3, 3, "L"), "3 missionaries, 3 cannibals on left, boat capacity 2"),
        (4, 4, 3, (4, 4, "L"), "4 missionaries, 4 cannibals on left, boat capacity 3"),
        (3, 2, 2, (3, 2, "L"), "3 missionaries, 2 cannibals on left, boat capacity 2"),
        (2, 2, 2, (2, 2, "L"), "2 missionaries, 2 cannibals on left, boat capacity 2"),
        (3, 3, 3, (3, 3, "L"), "3 missionaries, 3 cannibals on left, boat capacity 3"),
        (2, 2, 3, (2, 2, "L"), "2 missionaries, 2 cannibals on left, boat capacity 3"),
        (3, 3, 2, (1, 1, "L"), "1 missionary, 1 cannibal on left, boat capacity 2"),
        (4, 3, 2, (4, 3, "L"), "4 missionaries, 3 cannibals on left, boat capacity 2"),
        (4, 4, 2, (4, 4, "L"), "4 missionaries, 4 cannibals on left, boat capacity 2"),
        (5, 5, 2, (5, 5, "L"), "5 missionaries, 5 cannibals on left, boat capacity 2"),
    ]
    
    print("\n" + "=" * 80)
    print("UCS - MISSIONARIES AND CANNIBALS SOLVER")
    print("RUNNING 10 TEST CASES")
    print("=" * 80)
    
    results = []
    
    for i, (total_m, total_c, boat_capacity, start, desc) in enumerate(test_cases, 1):
        print(f"\nTest {i}: {desc}")
        print(f"Total: {total_m}M, {total_c}C | Boat Capacity: {boat_capacity}")
        print(f"Start: {start} -> Goal: {GOAL_STATE}")
        print("-" * 60)
        
        solver = MissionariesCannibalsUCS(total_m, total_c, boat_capacity, start, GOAL_STATE)
        result = solver.solve()
        
        if result['success']:
            print(f"Solution found!")
            print(f"Steps         : {result['steps']}")
            print(f"Cost          : {result['total_cost']}")
            print(f"Nodes expanded: {result['nodes_expanded']}")
            print(f"Max frontier  : {result['max_frontier']}")
            print(f"Time          : {result['time'] * 1000:.6f}ms")
            
            print_solution_path(result, total_m, total_c)
            
            results.append({
                'test': i,
                'total_m': total_m,
                'total_c': total_c,
                'capacity': boat_capacity,
                'start': start,
                'goal': GOAL_STATE,
                'desc': desc,
                'success': True,
                'steps': result['steps'],
                'cost': result['total_cost'],
                'nodes': result['nodes_expanded'],
                'frontier': result['max_frontier'],
                'time': result['time'],
                'path': result['path']
            })
        else:
            print(f"No solution found!")
            print(f"Nodes expanded: {result['nodes_expanded']}")
            print(f"Time          : {result['time'] * 1000:.6f}ms")
            
            print_failed_path(result, total_m, total_c)
            
            results.append({
                'test': i,
                'total_m': total_m,
                'total_c': total_c,
                'capacity': boat_capacity,
                'start': start,
                'goal': GOAL_STATE,
                'desc': desc,
                'success': False,
                'steps': None,
                'cost': None,
                'nodes': result['nodes_expanded'],
                'frontier': result['max_frontier'],
                'time': result['time'],
                'path': None
            })
    
    print_results_table(results)
    
    return results


if __name__ == "__main__":
    results = run_test_cases()