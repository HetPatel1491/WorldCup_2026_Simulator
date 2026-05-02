import pandas as pd
import sys
import os
import numpy as np
from tqdm import tqdm

# --- THE PATH FIX ---
# This finds the 'src' folder regardless of how you run the script
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

try:
    from engine import WorldCupMatchEngine
    print("✅ Successfully imported WorldCupMatchEngine!")
except ImportError as e:
    print(f"❌ Still can't find engine.py. Make sure it is in: {current_dir}")
    sys.exit(1)

def run_scenario(engine, t1, t2, n=1000):
    results = {"t1": 0, "t2": 0, "draw": 0}
    for _ in range(n):
        s1, s2 = engine.simulate_single_match(t1, t2)
        if s1 > s2: results["t1"] += 1
        elif s2 > s1: results["t2"] += 1
        else: results["draw"] += 1
    return results

def main():
    # Load data
    data_path = os.path.join(current_dir, '..', 'data', 'teams_2026.csv')
    df = pd.read_csv(data_path)
    stats = df.set_index('team').to_dict('index')
    engine = WorldCupMatchEngine(stats)

    print("\n🏟️ Simulating Scenario: France vs. Brazil (1,000 matches)")
    res = run_scenario(engine, "France", "Brazil")
    
    print(f"--- RESULTS ---")
    print(f"France Wins: {res['t1']/10}%")
    print(f"Brazil Wins: {res['t2']/10}%")
    print(f"Draws: {res['draw']/10}%")

if __name__ == "__main__":
    main()