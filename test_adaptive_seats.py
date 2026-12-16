import sys
from typing import Any, cast
from ai_engine import generate_adaptive_rooms, SeatingArranger, compute_seating_metrics
from sample_data import get_sample_30_students_df

if sys.platform.startswith("win"):
    cast(Any, sys.stdout).reconfigure(encoding="utf-8")

def test_adaptive_rooms():
    print("Testing Adaptive Room Scaling...")

    # 1. Test 30 Students requirement: Must generate 30-40 seats random
    for trial in range(5):
        rooms_30 = generate_adaptive_rooms(30, seed=trial + 10)
        tot_seats_30 = sum(r.total_seats for r in rooms_30)
        print(f"Trial {trial+1} (30 Students): Halls={len(rooms_30)}, Seats={tot_seats_30}")
        assert 30 <= tot_seats_30 <= 40, f"Expected 30-40 seats for 30 students, got {tot_seats_30}"
    print("✅ 30 students requirement passed (strictly 30-40 seats).")

    # 2. Test 300 Students: Scaled accordingly
    rooms_300 = generate_adaptive_rooms(300, seed=42)
    tot_seats_300 = sum(r.total_seats for r in rooms_300)
    print(f"300 Students: Halls={len(rooms_300)}, Seats={tot_seats_300}")
    assert len(rooms_300) >= 5, f"Expected at least 5 halls for 300 students, got {len(rooms_300)}"
    assert 300 <= tot_seats_300 <= 360, f"Expected 300-360 seats, got {tot_seats_300}"
    print("✅ 300 students requirement passed.")

    # 3. Test 500 Students: Scaled accordingly
    rooms_500 = generate_adaptive_rooms(500, seed=42)
    tot_seats_500 = sum(r.total_seats for r in rooms_500)
    print(f"500 Students: Halls={len(rooms_500)}, Seats={tot_seats_500}")
    assert len(rooms_500) >= 9, f"Expected at least 9 halls for 500 students, got {len(rooms_500)}"
    assert 500 <= tot_seats_500 <= 580, f"Expected 500-580 seats, got {tot_seats_500}"
    print("✅ 500 students requirement passed.")

    # 4. End-to-End Seating Optimization with 30 students
    df_30 = get_sample_30_students_df()
    arranger = SeatingArranger(df_30, rooms_30, seed=42)
    res_30 = arranger.arrange()
    metrics = compute_seating_metrics(res_30, len(df_30))
    print(f"30 Students Allocation: Clashes={metrics['clashes']}, Accuracy={metrics['accuracy']}%")
    assert metrics['clashes'] == 0, f"Expected 0 clashes, got {metrics['clashes']}"
    assert metrics['accuracy'] == 100.0
    print("✅ End-to-end 30 students allocation verified with 0 clashes!")

    print("\n🎉 ALL ADAPTIVE SEATING TESTS PASSED PERFECTLY!")

if __name__ == "__main__":
    test_adaptive_rooms()
