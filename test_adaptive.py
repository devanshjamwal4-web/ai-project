import random
import math

HALL_NAMES_POOL = [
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
    ("hall_aud_1", "Auditorium Hall A"),
    ("hall_aud_2", "Auditorium Hall B"),
]

def generate_adaptive_rooms(total_students: int, seed=None):
    rng = random.Random(seed) if seed is not None else random.Random()
    if total_students <= 0:
        return [("hall_ac_101", "Examination Hall AC-101", 5, 6)]

    if total_students <= 42:
        # 1 hall: for 30 students, yields 30-40 seats random
        max_limit = max(total_students + 6, 40)
        candidates = []
        for r in range(4, 9):
            for c in range(5, 9):
                seats = r * c
                if total_students <= seats <= max_limit:
                    candidates.append((r, c))
        if not candidates:
            candidates = [(math.ceil(total_students / 6), 6)]
        r, c = rng.choice(candidates)
        return [("hall_ac_101", "Examination Hall AC-101", r, c)]

    target_hall_size = 50
    num_halls = max(2, math.ceil(total_students / target_hall_size))
    target_total = math.ceil(total_students * rng.uniform(1.05, 1.15))
    base_per_hall = math.ceil(target_total / num_halls)

    rooms = []
    for i in range(num_halls):
        if i < len(HALL_NAMES_POOL):
            r_id, r_name = HALL_NAMES_POOL[i]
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
        rooms.append([r_id, r_name, r, c])

    # Ensure total capacity >= total_students
    while sum(rm[2] * rm[3] for rm in rooms) < total_students:
        idx = rng.randint(0, len(rooms) - 1)
        rooms[idx][2] += 1

    return [(rm[0], rm[1], rm[2], rm[3]) for rm in rooms]

if __name__ == "__main__":
    for N in [30, 30, 30, 45, 100, 300, 500, 554]:
        rooms = generate_adaptive_rooms(N)
        tot = sum(r[2]*r[3] for r in rooms)
        print(f"N={N:3d} => Halls={len(rooms):2d}, Total Seats={tot:3d}, Details={[(r[1], f'{r[2]}x{r[3]}={r[2]*r[3]}') for r in rooms]}")
