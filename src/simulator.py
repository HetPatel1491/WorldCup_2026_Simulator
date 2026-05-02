import pandas as pd
import numpy as np
import json
import os
import sys
from tqdm import tqdm

# Ensure we can import our Match Engine
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

from engine import WorldCupMatchEngine

class WorldCupSimulator:
    def __init__(self, df):
        self.df = df
        self.stats = df.set_index('team').to_dict('index')
        self.engine = WorldCupMatchEngine(self.stats)
        self.teams = df['team'].tolist()

    def print_morning_report(self):
        """Displays the 'Butterfly Effect' modifiers currently active."""
        path = os.path.join(current_dir, '..', 'data', 'live_updates.json')
        if os.path.exists(path):
            with open(path, 'r') as f:
                news = json.load(f)
            print("\n📰 --- MORNING SCOUTING REPORT ---")
            for team, details in news.items():
                impact = "📉 REDUCED" if details.get('atk_adj', 0) < 0 or details.get('def_adj', 0) < 0 else "📈 BOOSTED"
                reason = details.get('reason', 'No reason provided')
                print(f" > [{team.upper()}]: {impact} due to {reason}")
            print("----------------------------------\n")
        else:
            print("\n⚠️ No live updates found. Running on baseline data.\n")

    def run_group_stage(self):
        standings = {team: {"pts": 0, "gs": 0, "gc": 0, "group": self.stats[team]['group']} for team in self.teams}
        groups = self.df['group'].unique()
        
        for g in groups:
            group_teams = self.df[self.df['group'] == g]['team'].tolist()
            for i in range(len(group_teams)):
                for j in range(i + 1, len(group_teams)):
                    t1, t2 = group_teams[i], group_teams[j]
                    s1, s2 = self.engine.simulate_single_match(t1, t2)
                    
                    standings[t1]["gs"] += s1
                    standings[t1]["gc"] += s2
                    standings[t2]["gs"] += s2
                    standings[t2]["gc"] += s1
                    
                    if s1 > s2: standings[t1]["pts"] += 3
                    elif s2 > s1: standings[t2]["pts"] += 3
                    else:
                        standings[t1]["pts"] += 1
                        standings[t2]["pts"] += 1
        return standings

    def get_qualifiers(self, standings):
        df_standings = pd.DataFrame.from_dict(standings, orient='index')
        df_standings['gd'] = df_standings['gs'] - df_standings['gc']
        df_standings['team'] = df_standings.index
        
        qualified = []
        third_place_candidates = []
        
        for g in df_standings['group'].unique():
            group_res = df_standings[df_standings['group'] == g].sort_values(by=['pts', 'gd', 'gs'], ascending=False)
            qualified.extend(group_res.head(2)['team'].tolist())
            if len(group_res) >= 3:
                third_place_candidates.append(group_res.iloc[2])
            
        df_third = pd.DataFrame(third_place_candidates).sort_values(by=['pts', 'gd', 'gs'], ascending=False)
        qualified.extend(df_third.head(8)['team'].tolist())
        
        return qualified

    def run_knockout(self, qualified_teams):
        current_round = list(qualified_teams)
        np.random.shuffle(current_round)
        
        # Ensure even number of teams
        if len(current_round) % 2 != 0:
            current_round.pop()
            
        while len(current_round) > 1:
            next_round = []
            while len(current_round) >= 2:
                t1 = current_round.pop()
                t2 = current_round.pop()
                s1, s2 = self.engine.simulate_single_match(t1, t2)
                
                if s1 == s2:
                    winner = np.random.choice([t1, t2])
                else:
                    winner = t1 if s1 > s2 else t2
                next_round.append(winner)
            current_round = next_round
        return current_round[0] if current_round else "None"

def main():
    # 1. Setup
    data_path = os.path.join(current_dir, '..', 'data', 'teams_2026.csv')
    df = pd.read_csv(data_path)
    sim = WorldCupSimulator(df)
    
    # 2. Daily Briefing
    sim.print_morning_report()
    
    # 3. Monte Carlo Simulation
    win_counts = {team: 0 for team in sim.teams}
    iterations = 2000 # Increased for better stability
    
    print(f"🏆 Simulating {iterations} Tournament Permutations...")
    for _ in tqdm(range(iterations)):
        standings = sim.run_group_stage()
        qualifiers = sim.get_qualifiers(standings)
        winner = sim.run_knockout(qualifiers)
        win_counts[winner] += 1
        
    # 4. Process Results
    results = pd.Series(win_counts).sort_values(ascending=False)
    final_probs = (results / iterations * 100)
    
    print("\n--- 🏁 PROBABILITY TO WIN 2026 WORLD CUP ---")
    print(final_probs.head(10).round(2).apply(lambda x: f"{x}%"))
    
    # 5. Export to CSV for Daily Tracking
    export_path = os.path.join(current_dir, '..', 'data', 'latest_forecast.csv')
    final_probs.to_csv(export_path)
    print(f"\n📊 Forecast exported to {export_path}")

if __name__ == "__main__":
    main()