import pandas as pd
import matplotlib.pyplot as plt
import sys
import os

# Path fix for importing our simulator
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
from simulator import WorldCupSimulator

def main():
    # 1. Run the Simulation
    data_path = os.path.join(current_dir, '..', 'data', 'teams_2026.csv')
    df = pd.read_csv(data_path)
    sim = WorldCupSimulator(df)
    
    iterations = 2000 # More iterations for smoother data
    win_counts = {team: 0 for team in sim.teams}
    
    print(f"📊 Generating chart data over {iterations} simulations...")
    for _ in range(iterations):
        standings = sim.run_group_stage()
        qualifiers = sim.get_qualifiers(standings)
        winner = sim.run_knockout(qualifiers)
        win_counts[winner] += 1

    # 2. Process Data for Plotting
    res_series = pd.Series(win_counts).sort_values(ascending=True).tail(10) # Top 10
    res_pct = (res_series / iterations) * 100

    # 3. Create the Plot
    plt.style.use('ggplot')
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['#1f77b4' if x < 10 else '#d62728' for x in res_pct] # Highlight favorites
    res_pct.plot(kind='barh', color=colors, ax=ax)

    # Styling
    ax.set_title('2026 World Cup Win Probability (%)', fontsize=16, fontweight='bold')
    ax.set_xlabel('Probability (%)', fontsize=12)
    ax.set_ylabel('Country', fontsize=12)
    
    # Add labels to the ends of bars
    for i, v in enumerate(res_pct):
        ax.text(v + 0.2, i, f"{v:.1f}%", color='black', va='center', fontweight='bold')

    plt.tight_layout()
    
    # Save the chart to our results folder
    output_path = os.path.join(current_dir, '..', 'world_cup_forecast.png')
    plt.savefig(output_path)
    print(f"✅ Success! Chart saved as 'world_cup_forecast.png' in your main folder.")
    plt.show()

if __name__ == "__main__":
    main()