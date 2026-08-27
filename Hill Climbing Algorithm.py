"""
Missionaries & Cannibals

State:
    (missionaries_left, cannibals_left, boat_side)

Heuristic:
    h(state) = people_left + boat_penalty

where:
    people_left = missionaries_left + cannibals_left
    boat_penalty = 1.5 when boat is on RIGHT, otherwise 0

Lower heuristic = better state.
"""

from time import perf_counter

BOAT_RIGHT_PENALTY = 1.5
GOAL_STATE = (0, 0, "R")

class MissionariesCannibals:

    def __init__(self, total_m, total_c, boat_capacity):

        self.total_m = total_m
        self.total_c = total_c
        self.boat_capacity = boat_capacity

        self.goal_state = GOAL_STATE

        # Generate all possible boat loads according to the boat capacity.
        self.moves = []

        for m in range(boat_capacity + 1):
            for c in range(boat_capacity + 1):

                # Boat must carry at least 1 person and cannot exceed its capacity.
                if 1 <= m + c <= boat_capacity:
                    self.moves.append((m, c))

    def format_state(self, state):

        m_left, c_left, boat = state

        m_right = self.total_m - m_left
        c_right = self.total_c - c_left

        return (
            f"{state} | "
            f"Left = {m_left}M,{c_left}C | "
            f"Right = {m_right}M,{c_right}C | "
            f"Boat = {'LEFT' if boat == 'L' else 'RIGHT'}"
        )

    def validate_state(self, state):

        m_left, c_left, boat = state

        if boat not in ("L", "R"):
            return False, "Boat side must be L or R"

        if m_left < 0:
            return False, "Not enough missionaries on LEFT bank"

        if c_left < 0:
            return False, "Not enough cannibals on LEFT bank"

        if m_left > self.total_m:
            return False, "Too many missionaries on LEFT bank"

        if c_left > self.total_c:
            return False, "Too many cannibals on LEFT bank"

        m_right = self.total_m - m_left
        c_right = self.total_c - c_left

        # LEFT BANK
        if m_left > 0 and c_left > m_left:
            return False, (
                "Unsafe LEFT bank: "
                "cannibals outnumber missionaries"
            )

        # RIGHT BANK
        if m_right > 0 and c_right > m_right:
            return False, (
                "Unsafe RIGHT bank: "
                "cannibals outnumber missionaries"
            )

        return True, "Valid state"

    def heuristic_components(self, state):

        if state == self.goal_state:
            return {
                "people_left": 0,
                "boat_penalty": 0.0,
                "total": 0.0
            }

        m_left, c_left, boat = state

        people_left = m_left + c_left

        boat_penalty = (
            BOAT_RIGHT_PENALTY
            if boat == "R"
            else 0.0
        )

        total = people_left + boat_penalty

        return {
            "people_left": people_left,
            "boat_penalty": boat_penalty,
            "total": total
        }

    def heuristic(self, state):

        return self.heuristic_components(state)["total"]

    def move_name(self, move):

        m_move, c_move = move

        parts = []

        if m_move == 1:
            parts.append("1 Missionary")

        elif m_move > 1:
            parts.append(f"{m_move} Missionaries")

        if c_move == 1:
            parts.append("1 Cannibal")

        elif c_move > 1:
            parts.append(f"{c_move} Cannibals")

        return " + ".join(parts)

    def apply_move(self, state, move):

        m_left, c_left, boat = state

        m_move, c_move = move

        if boat == "L":

            new_state = (
                m_left - m_move,
                c_left - c_move,
                "R"
            )

            direction = "L -> R"

        else:

            new_state = (
                m_left + m_move,
                c_left + c_move,
                "L"
            )

            direction = "R -> L"

        return new_state, direction

    def evaluate_moves(self, state):

        evaluated = []

        for move in self.moves:

            candidate, direction = self.apply_move(
                state,
                move
            )

            valid, reason = self.validate_state(
                candidate
            )

            evaluated.append({
                "move": move,
                "move_name": self.move_name(move),
                "direction": direction,
                "candidate": candidate,
                "valid": valid,
                "reason": reason,
                "heuristic": (
                    self.heuristic(candidate)
                    if valid
                    else None
                )
            })

        return evaluated

    def print_heuristic(self, state, indent=""):

        comp = self.heuristic_components(state)

        print(
            f"{indent}h = people_left + boat_penalty "
            f"= {comp['people_left']} + "
            f"{comp['boat_penalty']} "
            f"= {comp['total']}"
        )

    def hill_climbing(
        self,
        start,
        goal=GOAL_STATE,
        trace=False
    ):

        # Validate start state
        valid, reason = self.validate_state(start)

        if not valid:
            raise ValueError(
                f"Invalid start state {start}: {reason}"
            )

        # Validate goal state
        valid, reason = self.validate_state(goal)

        if not valid:
            raise ValueError(
                f"Invalid goal state {goal}: {reason}"
            )

        current = start

        path = [current]
        accepted_moves = []

        iterations = 0
        expanded_states = 0
        generated_valid_neighbors = 0

        max_frontier = 0

        started = perf_counter()

        if trace:

            print("\n" + "#" * 105)
            print("START BASIC HILL CLIMBING")
            print("#" * 105)

            print(f"Missionaries  : {self.total_m}")
            print(f"Cannibals     : {self.total_c}")
            print(f"Boat Capacity : {self.boat_capacity}")

            print(
                f"Start: {self.format_state(start)}"
            )

            print(
                f"Goal : {self.format_state(goal)}"
            )

            print(
                f"Heuristic: people_left + "
                f"{BOAT_RIGHT_PENALTY} penalty "
                f"when boat is RIGHT"
            )

        while current != goal:

            iterations += 1

            if trace:

                print("\n" + "=" * 105)
                print(f"ITERATION {iterations}")
                print("=" * 105)

                print("\n[PROCESS 1] Current state")

                print(
                    " ",
                    self.format_state(current)
                )

                self.print_heuristic(
                    current,
                    "  "
                )

            evaluated = self.evaluate_moves(
                current
            )

            if trace:

                print(
                    "\n[PROCESS 2] "
                    "Evaluate possible boat moves"
                )

                for i, item in enumerate(
                    evaluated,
                    start=1
                ):

                    print(
                        f"\n  Candidate {i}"
                    )

                    print(
                        f"    Move      : "
                        f"{item['move_name']} "
                        f"({item['direction']})"
                    )

                    print(
                        f"    New state : "
                        f"{self.format_state(item['candidate'])}"
                    )

                    if not item["valid"]:

                        print(
                            "    Valid?    : NO"
                        )

                        print(
                            f"    Reject    : "
                            f"{item['reason']}"
                        )

                    else:

                        print(
                            "    Valid?    : YES"
                        )

                        print(
                            f"    Heuristic : "
                            f"{item['heuristic']}"
                        )


            valid_neighbors = [
                item
                for item in evaluated
                if item["valid"]
            ]

            expanded_states += 1

            generated_valid_neighbors += (
                len(valid_neighbors)
            )

            # Track maximum number of neighbours
            max_frontier = max(
                max_frontier,
                len(valid_neighbors)
            )

            if trace:

                print(
                    "\n[PROCESS 3] "
                    "Keep valid neighbours"
                )

                for i, item in enumerate(
                    valid_neighbors,
                    start=1
                ):

                    print(
                        f"  Neighbor {i}: "
                        f"{item['candidate']} | "
                        f"h={item['heuristic']} | "
                        f"{item['move_name']} "
                        f"({item['direction']})"
                    )

            if not valid_neighbors:

                elapsed = (
                    perf_counter() - started
                )

                return {
                    "success": False,
                    "reason": "No valid neighbour",
                    "path": path,
                    "accepted_moves": accepted_moves,
                    "iterations": iterations,
                    "expanded_states": expanded_states,
                    "generated_valid_neighbors":
                        generated_valid_neighbors,
                    "max_frontier":
                        max_frontier,
                    "elapsed_seconds":
                        elapsed,
                    "stuck_state":
                        current
                }

            best = min(
                valid_neighbors,
                key=lambda item: item["heuristic"]
            )

            current_h = self.heuristic(current)

            best_h = self.heuristic(
                best["candidate"]
            )

            if trace:

                print(
                    "\n[PROCESS 4] "
                    "Choose best neighbour"
                )

                print(
                    f"  Best move  : "
                    f"{best['move_name']} "
                    f"({best['direction']})"
                )

                print(
                    f"  Best state : "
                    f"{self.format_state(best['candidate'])}"
                )

                print(
                    f"  Current h  : {current_h}"
                )

                print(
                    f"  Best h     : {best_h}"
                )

            if best_h >= current_h:

                elapsed = (
                    perf_counter() - started
                )

                if trace:

                    print(
                        "\n[PROCESS 5] "
                        "REJECT AND STOP"
                    )

                    print(
                        "  Best neighbour is not "
                        "strictly better."
                    )

                    print(
                        f"  {best_h} >= {current_h}"
                    )

                    print(
                        "  Local optimum reached."
                    )

                return {
                    "success": False,
                    "reason":
                        "Local optimum / "
                        "no improving neighbour",
                    "path": path,
                    "accepted_moves":
                        accepted_moves,
                    "iterations":
                        iterations,
                    "expanded_states":
                        expanded_states,
                    "generated_valid_neighbors":
                        generated_valid_neighbors,
                    "max_frontier":
                        max_frontier,
                    "elapsed_seconds":
                        elapsed,
                    "stuck_state":
                        current
                }


            if trace:

                print(
                    "\n[PROCESS 5] "
                    "ACCEPT MOVE"
                )

                print(
                    f"  Improvement: "
                    f"{current_h} -> {best_h}"
                )

                print(
                    f"  Move accepted: "
                    f"{best['move_name']} "
                    f"({best['direction']})"
                )

            accepted_moves.append({
                "move":
                    best["move"],

                "move_name":
                    best["move_name"],

                "direction":
                    best["direction"],

                "state":
                    best["candidate"],

                "h_before":
                    current_h,

                "h_after":
                    best_h
            })

            current = best["candidate"]

            path.append(current)

        elapsed = perf_counter() - started

        if trace:

            print("\n" + "=" * 105)
            print("GOAL REACHED")
            print("=" * 105)

            print(
                self.format_state(current)
            )

        return {
            "success": True,
            "reason": "Goal reached",
            "path": path,
            "accepted_moves": accepted_moves,
            "iterations": iterations,
            "expanded_states": expanded_states,
            "generated_valid_neighbors":
                generated_valid_neighbors,
            "max_frontier":
                max_frontier,
            "elapsed_seconds":
                elapsed
        }

def print_solution_path(problem, result):

    if result["success"]:
        print("\nMissionaries and Cannibals solution:")
    else:
        print(
            "\nMissionaries and Cannibals — "
            "path followed until stuck:"
        )

    print(
        "CannibalLeft, MissionaryLeft, "
        "Boat, CannibalRight, MissionaryRight"
    )

    for state in result["path"]:

        m_left, c_left, boat = state

        m_right = problem.total_m - m_left
        c_right = problem.total_c - c_left

        boat_text = (
            "left"
            if boat == "L"
            else "right"
        )

        print(
            f"( {c_left} , "
            f"{m_left} , "
            f"{boat_text:<5} , "
            f"{c_right} , "
            f"{m_right} )"
        )

    if not result["success"]:

        stuck = result.get("stuck_state")

        if stuck is not None:

            print(
                f"\nStuck at state: "
                f"{problem.format_state(stuck)}"
            )

def print_final_result(
    test_no,
    config,
    result,
    problem
):

    print("\n" + "=" * 80)

    # Test description
    print(
        f"Test {test_no}: "
        f"{config['total_m']} missionaries, "
        f"{config['total_c']} cannibals on left, "
        f"boat capacity {config['boat_capacity']}"
    )

    print(
        f"Total: "
        f"{config['total_m']}M, "
        f"{config['total_c']}C | "
        f"Boat Capacity: "
        f"{config['boat_capacity']}"
    )

    print(
        f"Start: "
        f"{config['start_state']} "
        f"-> Goal: "
        f"{GOAL_STATE}"
    )

    print("-" * 80)

    if result["success"]:

        print("Solution found!")

    else:

        print("No solution found!")

    steps = len(result["accepted_moves"])

    cost = steps

    print(
        f"Steps          : {steps}"
    )

    print(
        f"Cost           : {cost}"
    )

    print(
        f"Nodes expanded : "
        f"{result['expanded_states']}"
    )

    print(
        f"Max frontier   : "
        f"{result['max_frontier']}"
    )

    print(
        f"Time           : "
        f"{result['elapsed_seconds'] * 1000:.6f}ms"
    )

    if not result["success"]:

        print(
            f"Reason         : "
            f"{result['reason']}"
        )

    print_solution_path(
        problem,
        result
    )

def run_all_tests(
    problem_configs,
    show_full_process=False
):

    if len(problem_configs) != 10:

        raise ValueError(
            "Exactly 10 test cases are required."
        )

    configurations = [

        (
            config["total_m"],
            config["total_c"],
            config["boat_capacity"],
            config["start_state"]
        )

        for config in problem_configs
    ]

    if len(set(configurations)) != 10:

        raise ValueError(
            "Duplicate test configurations detected."
        )

    results = []

    for test_no, config in enumerate(
        problem_configs,
        start=1
    ):

        problem = MissionariesCannibals(

            total_m=
                config["total_m"],

            total_c=
                config["total_c"],

            boat_capacity=
                config["boat_capacity"]
        )

        result = problem.hill_climbing(

            start=
                config["start_state"],

            goal=
                GOAL_STATE,

            trace=
                show_full_process
        )

        results.append(result)

        print_final_result(

            test_no,

            config,

            result,

            problem
        )

    return results

def print_overall_summary(
    problem_configs,
    results
):

    solved = sum(

        1

        for result in results

        if result["success"]
    )

    failed = len(results) - solved


    print("\n\n" + "=" * 90)

    print(
        "OVERALL EXPERIMENT SUMMARY"
    )

    print("=" * 90)

    print(
        f"{'Test':<6}"
        f"{'M':<5}"
        f"{'C':<5}"
        f"{'Cap':<6}"
        f"{'Start':<18}"
        f"{'Success':<10}"
        f"{'Steps':<8}"
        f"{'Cost':<8}"
        f"{'Time(ms)':<12}"
    )

    print("-" * 90)

    for test_no, (
        config,
        result
    ) in enumerate(

        zip(
            problem_configs,
            results
        ),

        start=1
    ):

        steps = len(
            result["accepted_moves"]
        )

        print(

            f"{test_no:<6}"

            f"{config['total_m']:<5}"

            f"{config['total_c']:<5}"

            f"{config['boat_capacity']:<6}"

            f"{str(config['start_state']):<18}"

            f"{str(result['success']):<10}"

            f"{steps:<8}"

            f"{steps:<8}"

            f"{result['elapsed_seconds'] * 1000:<12.4f}"
        )


    print("-" * 90)


    print(
        f"Total tests  : "
        f"{len(results)}"
    )

    print(
        f"Solved       : "
        f"{solved}"
    )

    print(
        f"Failed       : "
        f"{failed}"
    )

    print(
        f"Success rate : "
        f"{solved / len(results) * 100:.2f}%"
    )

    print(
        f"Failure rate : "
        f"{failed / len(results) * 100:.2f}%"
    )

def main():

    print("=" * 80)

    print(
        "MISSIONARIES & CANNIBALS"
    )

    print(
        "BASIC HILL CLIMBING — "
        "MULTI-MOVE HEURISTIC VERSION"
    )

    print("=" * 80)

    problem_configs = [
        # Test, total_m, total_c, boat_capacity, start_state
        {"total_m": 3, "total_c": 3, "boat_capacity": 2, "start_state": (3, 3, "L")},  # Test 1
        {"total_m": 4, "total_c": 4, "boat_capacity": 3, "start_state": (4, 4, "L")},  # Test 2
        {"total_m": 3, "total_c": 2, "boat_capacity": 2, "start_state": (3, 2, "L")},  # Test 3
        {"total_m": 2, "total_c": 2, "boat_capacity": 2, "start_state": (2, 2, "L")},  # Test 4
        {"total_m": 3, "total_c": 3, "boat_capacity": 3, "start_state": (3, 3, "L")},  # Test 5
        {"total_m": 2, "total_c": 2, "boat_capacity": 3, "start_state": (2, 2, "L")},  # Test 6
        {"total_m": 3, "total_c": 3, "boat_capacity": 2, "start_state": (1, 1, "L")},  # Test 7
        {"total_m": 4, "total_c": 3, "boat_capacity": 2, "start_state": (4, 3, "L")},  # Test 8
        {"total_m": 4, "total_c": 4, "boat_capacity": 2, "start_state": (4, 4, "L")},  # Test 9
        {"total_m": 5, "total_c": 5, "boat_capacity": 2, "start_state": (5, 5, "L")},  # Test 10
    ]

    SHOW_FULL_PROCESS = False

    results = run_all_tests(

        problem_configs,

        show_full_process=
            SHOW_FULL_PROCESS
    )

    print_overall_summary(

        problem_configs,

        results
    )

if __name__ == "__main__":
    main()
