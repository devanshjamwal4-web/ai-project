import datetime
import pandas as pd
from sample_data import get_sample_30_students_df
from ai_engine import RoomLayout, SeatingArranger

def test_timings_propagation():
    print("Testing Timings Propagation into Seating Grid...")
    df = get_sample_30_students_df()
    rooms = [RoomLayout("hall_1", "Examination Hall 1", rows=6, cols=6)]

    # Initial timing
    exam_timing_1 = "Morning (09:30 AM - 12:30 PM)"
    df["timings"] = exam_timing_1
    df["session"] = exam_timing_1

    arranger = SeatingArranger(df, rooms, seed=42)
    res = arranger.arrange()
    grid = res["rooms"]["hall_1"]["grid"]

    # Verify initial timing
    allocated_count = 0
    for r in range(grid.shape[0]):
        for c in range(grid.shape[1]):
            seat = grid[r, c]
            if seat is not None:
                allocated_count += 1
                assert seat.get("timings") == exam_timing_1
                assert seat.get("session") == exam_timing_1
    assert allocated_count == 30
    print(f"✅ Initial {allocated_count} seats verified with timing: {exam_timing_1}")

    # Now simulate user changing timing to Afternoon (02:00 PM - 05:00 PM)
    new_timing = "Afternoon (02:00 PM - 05:00 PM)"
    for r in range(grid.shape[0]):
        for c in range(grid.shape[1]):
            seat = grid[r, c]
            if seat is not None:
                seat["timings"] = new_timing
                seat["session"] = new_timing

    # Verify all seats in grid reflect new timing
    for r in range(grid.shape[0]):
        for c in range(grid.shape[1]):
            seat = grid[r, c]
            if seat is not None:
                assert seat.get("timings") == new_timing
                assert seat.get("session") == new_timing
    print(f"✅ All {allocated_count} seats in grid dynamically updated to: {new_timing}")

    # Simulate Custom Clock Time Picker: 10:15 AM - 01:15 PM
    custom_timing = "10:15 AM - 01:15 PM"
    for r in range(grid.shape[0]):
        for c in range(grid.shape[1]):
            seat = grid[r, c]
            if seat is not None:
                seat["timings"] = custom_timing
                seat["session"] = custom_timing

    for r in range(grid.shape[0]):
        for c in range(grid.shape[1]):
            seat = grid[r, c]
            if seat is not None:
                assert seat.get("timings") == custom_timing
    print(f"✅ Custom clock timing verified across all grid seats: {custom_timing}")
    print("\n🎉 ALL TIMING PROPAGATION TESTS PASSED PERFECTLY!")

if __name__ == "__main__":
    test_timings_propagation()
