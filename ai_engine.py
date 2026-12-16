"""
Core Shuffling & Seating Engine for Examination Seating Arrangement System.
Implements:
1. Fisher-Yates (Knuth) Algorithm for unbiased randomized shuffling.
2. Row & Column Alternating Department Constraints (Horizontal & Vertical anti-cheating separation).
3. Dynamic room capacity auto-scaling to prevent student cutoff.
4. Conflict auditing, Manhattan distance evaluation, and instant reshuffle capabilities.
"""

import math
import random
from typing import Any, Dict, List, Optional, Tuple, cast
import numpy as np
import pandas as pd


def fisher_yates_shuffle(items: List[Any], rng: Optional[random.Random] = None) -> List[Any]:
    """
    Fisher-Yates (Knuth) Shuffle algorithm.
    Guarantees mathematically unbiased O(N) random permutation.
    """
    arr = list(items)
    n = len(arr)
    if rng is None:
        rng = random.Random()
    for i in range(n - 1, 0, -1):
        j = rng.randint(0, i)
        arr[i], arr[j] = arr[j], arr[i]
    return arr


class RoomLayout:
    """Represents a physical examination hall layout with rows and columns."""
    def __init__(self, room_id: str, name: str, rows: int = 5, cols: int = 5, bench_capacity: int = 1):
        self.room_id = room_id
        self.name = name
        self.rows = max(2, rows)
        self.cols = max(2, cols)
        self.bench_capacity = bench_capacity
        self.total_seats = self.rows * self.cols * self.bench_capacity

    def to_dict(self) -> Dict[str, Any]:
        return {
            "room_id": self.room_id,
            "name": self.name,
            "rows": self.rows,
            "cols": self.cols,
            "bench_capacity": self.bench_capacity,
            "total_seats": self.total_seats
        }


def auto_scale_rooms(current_rooms: List[RoomLayout], total_students: int) -> List[RoomLayout]:
    """
    Ensure the examination rooms have sufficient capacity to seat all uploaded students.
    Adds additional examination halls if needed.
    """
    if not current_rooms:
        return generate_adaptive_rooms(total_students)

    current_capacity = sum(r.total_seats for r in current_rooms)
    if current_capacity >= total_students or total_students == 0:
        return current_rooms

    rooms = list(current_rooms)
    hall_counter = len(rooms) + 1

    # Standard hall size: 5 rows x 6 cols = 30 seats
    while sum(r.total_seats for r in rooms) < total_students:
        r_id = f"room_hall_{hall_counter}"
        r_name = f"Examination Hall {chr(64 + ((hall_counter - 1) % 26) + 1)} ({100 + hall_counter})"
        rooms.append(RoomLayout(r_id, r_name, rows=5, cols=6))
        hall_counter += 1

    return rooms


ADAPTIVE_HALL_NAMES_POOL = [
    ("hall_ac_216", "Examination Hall AC-216"),
    ("hall_ac_317", "Examination Hall AC-317"),
    ("hall_ac_210", "Examination Hall AC-210"),
    ("hall_ac_215", "Examination Hall AC-215"),
    ("hall_ac_311", "Examination Hall AC-311"),
    ("hall_ac_110", "Examination Hall AC-110"),
    ("hall_ac_114", "Examination Hall AC-114"),
    ("hall_ac_211", "Examination Hall AC-211"),
    ("hall_ac_312", "Examination Hall AC-312"),
    ("hall_ac_111", "Examination Hall AC-111"),
    ("hall_ac_301", "Examination Hall AC-301"),
    ("hall_ac_315", "Examination Hall AC-315"),
    ("hall_ac_401", "Examination Hall AC-401"),
    ("hall_ac_402", "Examination Hall AC-402"),
    ("hall_ac_405", "Examination Hall AC-405"),
    ("hall_ac_410", "Examination Hall AC-410"),
    ("hall_lt_1", "Lecture Theatre LT-1"),
    ("hall_lt_2", "Lecture Theatre LT-2"),
    ("hall_lt_3", "Lecture Theatre LT-3"),
    ("hall_aud_1", "Main Auditorium Hall A"),
    ("hall_aud_2", "Main Auditorium Hall B"),
]


def generate_adaptive_rooms(total_students: int, seed: Optional[int] = None) -> List[RoomLayout]:
    """
    Dynamically generates examination rooms and seats according to student roster size.
    - If total_students <= 42 (e.g. 30 students): creates 1 hall with 30-40 seats random.
    - If total_students > 42 (e.g. 300, 500): creates multiple halls of ~50-60 seats,
      scaling total capacity with an optimal 5%-15% buffer.
    """
    rng = random.Random(seed) if seed is not None else random.Random()
    if total_students <= 0:
        return [RoomLayout("hall_ac_101", "Examination Hall AC-101", 5, 6, bench_capacity=1)]

    # Single hall for small rosters (e.g. 30 students -> 30 to 40 seats)
    if total_students <= 42:
        max_limit = max(total_students + 6, 40)
        candidates = []
        for r in range(4, 9):
            for c in range(5, 9):
                seats = r * c
                if total_students <= seats <= max_limit:
                    candidates.append((r, c))
        if not candidates:
            candidates = [(max(2, math.ceil(total_students / 6)), 6)]
        r, c = rng.choice(candidates)
        return [RoomLayout("hall_ac_101", "Examination Hall AC-101", rows=r, cols=c, bench_capacity=1)]

    # Multi-hall configuration for larger rosters (aim for ~50-60 seats per hall)
    target_hall_size = 50
    num_halls = max(2, math.ceil(total_students / target_hall_size))
    target_total = math.ceil(total_students * rng.uniform(1.05, 1.15))
    base_per_hall = math.ceil(target_total / num_halls)

    rooms: List[RoomLayout] = []
    for i in range(num_halls):
        if i < len(ADAPTIVE_HALL_NAMES_POOL):
            r_id, r_name = ADAPTIVE_HALL_NAMES_POOL[i]
        else:
            r_id, r_name = f"hall_ac_{500+i}", f"Examination Hall AC-{500+i}"

        candidates = []
        for r in range(5, 10):
            for c in range(6, 11):
                if abs(r * c - base_per_hall) <= 7:
                    candidates.append((r, c))
        if not candidates:
            candidates = [(6, 9), (7, 8), (6, 10), (7, 9)]
        r, c = rng.choice(candidates)
        rooms.append(RoomLayout(r_id, r_name, rows=r, cols=c, bench_capacity=1))

    # Ensure total capacity >= total_students
    while sum(rm.total_seats for rm in rooms) < total_students:
        idx = rng.randint(0, len(rooms) - 1)
        rooms[idx].rows += 1
        rooms[idx].total_seats = rooms[idx].rows * rooms[idx].cols * rooms[idx].bench_capacity

    return rooms


class SeatingArranger:
    """
    Examination Seating Arranger utilizing Fisher-Yates Shuffling and
    Row-Column alternating department allocation.
    """
    def __init__(
        self,
        students_df: pd.DataFrame,
        rooms: List[RoomLayout],
        seed: Optional[int] = None
    ):
        self.students_df = students_df.copy()
        self.seed = seed
        self.rng = random.Random(seed)
        # Ensure rooms have enough seats for all students
        self.rooms = auto_scale_rooms(rooms, len(self.students_df))

    def _get_orthogonal_neighbors(self, r: int, c: int, rows: int, cols: int) -> List[Tuple[int, int]]:
        """Return direct horizontal and vertical neighbors (left, right, front, back)."""
        neighbors = []
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                neighbors.append((nr, nc))
        return neighbors

    def calculate_clashes(self, grid: np.ndarray) -> Tuple[int, List[Dict[str, Any]]]:
        """
        Count instances where adjacent seats (horizontal or vertical) share the same department.
        Returns (clash_count, clash_details).
        """
        rows, cols = grid.shape
        clash_count = 0
        clash_details = []
        visited_pairs = set()

        for r in range(rows):
            for c in range(cols):
                seat = grid[r, c]
                if seat is None or not isinstance(seat, dict):
                    continue
                dept = seat.get("department")

                for nr, nc in self._get_orthogonal_neighbors(r, c, rows, cols):
                    n_seat = grid[nr, nc]
                    if n_seat is not None and isinstance(n_seat, dict):
                        if dept == n_seat.get("department"):
                            pair_key = tuple(sorted([(r, c), (nr, nc)]))
                            if pair_key not in visited_pairs:
                                visited_pairs.add(pair_key)
                                clash_count += 1
                                clash_details.append({
                                    "seat1": f"R{r+1}-C{c+1}",
                                    "seat2": f"R{nr+1}-C{nc+1}",
                                    "department": dept,
                                    "type": "Adjacent Seat Clash"
                                })

        return clash_count, clash_details

    def arrange(self) -> Dict[str, Any]:
        """
        Executes the Fisher-Yates Shuffling & 2D Alternating Department Assignment.
        """
        if self.students_df.empty:
            return {"rooms": {}, "total_clashes": 0, "clashes_list": [], "unassigned_count": 0}

        students: List[Dict[str, Any]] = [
            cast(Dict[str, Any], record)
            for record in self.students_df.to_dict("records")
        ]
        total_count = len(students)

        # 1. Inspect departments
        dept_groups: Dict[str, List[Dict[str, Any]]] = {}
        for s in students:
            dept = s.get("department", "GENERAL")
            dept_groups.setdefault(dept, []).append(s)

        # Handle single department uploaded PDF: alternate by Set A / Set B so adjacent seats differ
        if len(dept_groups) == 1:
            sole_dept = list(dept_groups.keys())[0]
            sole_students = dept_groups[sole_dept]
            dept_groups = {
                f"{sole_dept} (Set A)": [],
                f"{sole_dept} (Set B)": []
            }
            for i, st in enumerate(sole_students):
                st_copy = dict(st)
                if i % 2 == 0:
                    st_copy["department"] = f"{sole_dept} (Set A)"
                    dept_groups[f"{sole_dept} (Set A)"].append(st_copy)
                else:
                    st_copy["department"] = f"{sole_dept} (Set B)"
                    dept_groups[f"{sole_dept} (Set B)"].append(st_copy)

        # 2. Apply Fisher-Yates shuffle within each department pool
        for dept in dept_groups:
            dept_groups[dept] = fisher_yates_shuffle(dept_groups[dept], self.rng)

        dept_names = sorted(dept_groups.keys(), key=lambda d: len(dept_groups[d]), reverse=True)
        # Randomize initial department order using Fisher-Yates
        dept_names = fisher_yates_shuffle(dept_names, self.rng)
        num_depts = len(dept_names)

        # 3. Allocate seats across rooms with 2D checkerboard / modular alternating pattern
        rooms_output = {}
        total_clashes = 0
        all_clashes_list = []
        assigned_total = 0

        for room in self.rooms:
            grid = np.empty((room.rows, room.cols), dtype=object)

            for r in range(room.rows):
                for c in range(room.cols):
                    # Check if any candidates remain in any department
                    remaining_depts = [d for d in dept_names if len(dept_groups[d]) > 0]
                    if not remaining_depts:
                        grid[r, c] = None
                        continue

                    # Ideal alternating target department for (r, c)
                    target_dept = dept_names[(r + c) % num_depts]

                    # Neighbors already placed
                    forbidden_depts = set()
                    if c > 0 and grid[r, c - 1] is not None:
                        forbidden_depts.add(grid[r, c - 1].get("department"))
                    if r > 0 and grid[r - 1, c] is not None:
                        forbidden_depts.add(grid[r - 1, c].get("department"))

                    # Pick best available candidate
                    selected_dept = None
                    if target_dept in dept_groups and len(dept_groups[target_dept]) > 0 and target_dept not in forbidden_depts:
                        selected_dept = target_dept
                    else:
                        # Find non-conflicting pool with highest remaining count
                        viable = [d for d in remaining_depts if d not in forbidden_depts]
                        if viable:
                            selected_dept = max(viable, key=lambda d: len(dept_groups[d]))
                        else:
                            # Fallback to pool with most candidates
                            selected_dept = max(remaining_depts, key=lambda d: len(dept_groups[d]))

                    student = dept_groups[selected_dept].pop(0)
                    grid[r, c] = student
                    assigned_total += 1

            # Conflict swap refinement pass
            rows, cols = grid.shape
            occupied = [(r, c) for r in range(rows) for c in range(cols) if grid[r, c] is not None]
            c_count, _ = self.calculate_clashes(grid)

            if c_count > 0 and len(occupied) > 1:
                for _ in range(600):
                    if c_count == 0:
                        break
                    (r1, c1), (r2, c2) = self.rng.sample(occupied, 2)
                    grid[r1, c1], grid[r2, c2] = grid[r2, c2], grid[r1, c1]
                    new_c, _ = self.calculate_clashes(grid)
                    if new_c < c_count:
                        c_count = new_c
                    else:
                        # Revert
                        grid[r1, c1], grid[r2, c2] = grid[r2, c2], grid[r1, c1]

            final_c, final_details = self.calculate_clashes(grid)
            total_clashes += final_c
            all_clashes_list.extend([{"room": room.name, **d} for d in final_details])

            rooms_output[room.room_id] = {
                "layout": room,
                "grid": grid,
                "clash_count": final_c,
                "clashes": final_details
            }

        unassigned_count = max(0, total_count - assigned_total)

        return {
            "rooms": rooms_output,
            "total_clashes": total_clashes,
            "clashes_list": all_clashes_list,
            "unassigned_count": unassigned_count
        }

    def solve(self) -> Dict[str, Any]:
        """Backward compatibility alias for arrange()."""
        return self.arrange()


# Maintain backward compatibility aliases
AISeatingOptimizer = SeatingArranger

__all__ = [
    "RoomLayout",
    "SeatingArranger",
    "AISeatingOptimizer",
    "compute_seating_metrics",
    "auto_scale_rooms",
    "generate_adaptive_rooms",
    "ADAPTIVE_HALL_NAMES_POOL",
    "fisher_yates_shuffle"
]


def compute_seating_metrics(allocation_result: Dict[str, Any], total_students: int) -> Dict[str, Any]:
    """
    Computes key evaluation and anti-cheating metrics:
    - Zero-Clash Accuracy %
    - Mean Manhattan separation distance
    - Department Shannon Entropy
    - Seat utilization rate
    """
    rooms = allocation_result.get("rooms", {})
    if not rooms:
        return {
            "accuracy": 0.0,
            "total_seats": 0,
            "assigned_seats": 0,
            "utilization": 0.0,
            "mean_manhattan": 0.0,
            "entropy": 0.0,
            "clashes": 0
        }

    total_seats = sum(r["layout"].total_seats for r in rooms.values())
    assigned_count = 0
    manhattan_distances = []
    dept_counts: Dict[str, int] = {}
    total_clashes = allocation_result.get("total_clashes", 0)

    for r_data in rooms.values():
        grid = r_data["grid"]
        rows, cols = grid.shape
        dept_positions: Dict[str, List[Tuple[int, int]]] = {}

        for r in range(rows):
            for c in range(cols):
                seat = grid[r, c]
                if seat is not None and isinstance(seat, dict):
                    assigned_count += 1
                    dept = seat.get("department", "UNKNOWN")
                    dept_counts[dept] = dept_counts.get(dept, 0) + 1
                    dept_positions.setdefault(dept, []).append((r, c))

        # Compute pairwise Manhattan distance between same department candidates
        for dept, positions in dept_positions.items():
            if len(positions) > 1:
                for i in range(len(positions)):
                    for j in range(i + 1, min(len(positions), i + 6)):
                        r1, c1 = positions[i]
                        r2, c2 = positions[j]
                        dist = abs(r1 - r2) + abs(c1 - c2)
                        manhattan_distances.append(dist)

    capacity = max(total_seats, total_students)
    utilization = (assigned_count / capacity * 100.0) if capacity > 0 else 0.0
    accuracy = max(0.0, 100.0 - (total_clashes * 10.0 / max(1, assigned_count) * 100.0))
    mean_dist = float(np.mean(manhattan_distances)) if manhattan_distances else 0.0

    # Shannon Entropy of department allocation
    total_d = sum(dept_counts.values())
    entropy = 0.0
    if total_d > 0:
        for count in dept_counts.values():
            p = count / total_d
            if p > 0:
                entropy -= p * math.log2(p)

    return {
        "accuracy": round(accuracy, 2),
        "total_seats": total_seats,
        "assigned_seats": assigned_count,
        "utilization": round(utilization, 1),
        "mean_manhattan": round(mean_dist, 2),
        "entropy": round(entropy, 2),
        "clashes": total_clashes
    }
