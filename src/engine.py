import numpy as np
from scipy.stats import poisson
import json
import os

class WorldCupMatchEngine:
    def __init__(self, team_data):
        self.team_data = team_data
        self.avg_goals = 1.35 
        self.live_mods = self._load_live_updates()

    def _load_live_updates(self):
        # Look for the news file in the data folder
        path = os.path.join(os.path.dirname(__file__), '..', 'data', 'live_updates.json')
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def calculate_lambda(self, team, opponent):
        # 1. Base Stats from CSV
        atk_mod = self.team_data[team]['atk']
        def_mod = self.team_data[opponent]['def']
        
        # 2. Bench Strength / Cushion Logic
        # Top-tier teams handle injuries better
        team_bench = 0.05 if self.team_data[team]['pts'] > 1700 else 0.02
        opp_bench = 0.05 if self.team_data[opponent]['pts'] > 1700 else 0.02
        
        # 3. Live Adjustments
        live_atk_adj = self.live_mods.get(team, {}).get('atk_adj', 0.0)
        live_def_adj = self.live_mods.get(opponent, {}).get('def_adj', 0.0)
        
        # Apply Bench Cushion: If there's a penalty, the bench absorbs some of it
        final_atk = atk_mod + (live_atk_adj + team_bench if live_atk_adj < 0 else live_atk_adj)
        final_def = def_mod + (live_def_adj + opp_bench if live_def_adj < 0 else live_def_adj)
        
        # 4. Strength Calculations
        base_strength = self.team_data[team]['pts'] / 1800
        opp_weakness = 2.0 - (self.team_data[opponent]['pts'] / 1800)
        
        return self.avg_goals * base_strength * opp_weakness * final_atk * final_def

    def predict_score_probs(self, team1, team2, max_goals=6):
        lambda1 = self.calculate_lambda(team1, team2)
        lambda2 = self.calculate_lambda(team2, team1)
        
        probs = np.outer(
            poisson.pmf(np.arange(max_goals + 1), lambda1),
            poisson.pmf(np.arange(max_goals + 1), lambda2)
        )
        return probs

    def simulate_single_match(self, team1, team2):
        probs = self.predict_score_probs(team1, team2)
        # Normalize probabilities to ensure they sum to 1
        probs_norm = probs.flatten() / probs.sum()
        score_flat_idx = np.random.choice(probs.size, p=probs_norm)
        t1_goals, t2_goals = np.unravel_index(score_flat_idx, probs.shape)
        return t1_goals, t2_goals