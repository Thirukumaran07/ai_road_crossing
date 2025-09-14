import time
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

# ---------------------------------------------------------------
# 1. Train priority model (synthetic data)
# ---------------------------------------------------------------
np.random.seed(42)
N = 1000
vehicles = np.random.randint(0, 60, N)
people   = np.random.randint(0, 80, N)

priority = []
for v, p in zip(vehicles, people):
    if p > 30 and v < 20:
        priority.append("ped")
    elif v > 30 and p < 15:
        priority.append("veh")
    else:
        priority.append("mix")

priority_model = Pipeline([
    ("clf", RandomForestClassifier(n_estimators=100, random_state=42))
])
priority_model.fit(np.c_[vehicles, people], priority)

print("\n--- Smart Crosswalk Controller with Dual Timers ---")
print("Press Ctrl+C to stop.\n")

# ---------------------------------------------------------------
# 2. Real-time loop
# ---------------------------------------------------------------
while True:
    try:
        v = int(input("Current vehicle count: "))
        p = int(input("Current people waiting: "))

        pred = priority_model.predict([[v, p]])[0]

        # Decide lights and durations
        if pred == "ped":
            vehicle_light = "RED"
            walk_light    = "GREEN"
            walk_dur      = max(15, min(40, p))      # walk time scales with people
            veh_dur       = 0                        # vehicles stopped
        elif pred == "veh":
            vehicle_light = "GREEN"
            walk_light    = "RED"
            veh_dur       = max(15, min(40, v))      # green time scales with vehicles
            walk_dur      = 0
        else:  # transition
            vehicle_light = "YELLOW"
            walk_light    = "RED"
            veh_dur       = 10
            walk_dur      = 0

        # Pick the loop duration = max of both timers so both can count down
        loop_dur = max(veh_dur, walk_dur)

        print(f"\nPriority: {pred.upper()}")
        print(f"Vehicle Signal : {vehicle_light}  ({veh_dur}s)")
        print(f"Walk Signal    : {walk_light}  ({walk_dur}s)")
        print("-" * 55)

        # Countdown showing BOTH clocks
        for sec in range(loop_dur, 0, -1):
            v_rem = max(0, veh_dur - (loop_dur - sec))
            w_rem = max(0, walk_dur - (loop_dur - sec))
            print(
                f"Vehicle {vehicle_light:<6} | {v_rem:02d}s "
                f"|| Walk {walk_light:<5} | {w_rem:02d}s",
                end="\r",
                flush=True
            )
            time.sleep(1)
        print()  # newline after countdown

        print("\n--- Re-evaluating conditions ---\n")

    except KeyboardInterrupt:
        print("\nController stopped.")
        break
    except ValueError:
        print("Please enter valid integers.\n")
