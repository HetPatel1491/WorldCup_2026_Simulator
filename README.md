# 🏆 World Cup 2026 Simulator
### *Data-Driven Tournament Forecasting*

A high-performance **Monte Carlo** simulation engine designed to quantify the probabilities of the 2026 World Cup outcomes. This system integrates real-time football news with a **Poisson-distributed** scoring model to predict results with professional-grade accuracy.

---

### 🛠️ Technical Stack
*   **Python 3.10+**: Core logic and simulation environment.
*   **NumPy & SciPy**: Statistical distribution and probability matrix math.
*   **Pandas**: Data management and group stage standings.
*   **TQDM**: Simulation progress tracking.
*   **JSON**: Dynamic "Live News" integration.

---

### 📊 Core Features
*   **Monte Carlo Engine**: Runs thousands of tournament permutations to generate win probabilities.
*   **Dynamic News Integration**: Adjusts team performance in real-time via `live_updates.json`.
*   **Bench Strength Logic**: Models the impact of roster depth on top-tier national teams.
*   **Automated Reporting**: Generates a "Morning Scouting Report" and exports forecasts to CSV.

---

### 📈 Latest Forecast (May 2026)
1. **Brazil**: 13.55%
2. **Argentina**: 10.10%
3. **France**: 8.80%
4. **Germany**: 8.00%
5. **USA**: 7.25%