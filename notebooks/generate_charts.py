import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure path resolution works even if executed from notebooks folder
base_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(base_dir, '..', 'data', 'raw', 'simulation_telemetry.csv')
output_dir = os.path.join(base_dir, '..', 'data', 'processed')
output_img = os.path.join(output_dir, 'simulation_evaluation1.png')

# Load collected physical dataset
if not os.path.exists(csv_path) or os.path.getsize(csv_path) == 0:
    print(f"[-] Error: Telemetry file not found or empty at {csv_path}.")
    print("[!] Please run 'python src/client/sim_orchestrator.py' first to generate data!")
    exit(1)

df = pd.read_csv(csv_path)

# Strip hidden spaces or capitalization formatting from the column headers
df.columns = df.columns.str.strip().str.lower()

# Verify if required processed metrics exist
required_cols = ['scenario', 'status_code', 'rtt_ms']
missing_cols = [col for col in required_cols if col not in df.columns]

if missing_cols:
    print(f"[-] Error: Missing required columns {missing_cols} in your CSV file.")
    print(f"[!] Your current CSV columns are: {list(df.columns)}")
    print("[*] Re-run your 'sim_orchestrator.py' script to overwrite with correct headers.")
    exit(1)

plt.style.use('seaborn-v0_8-whitegrid')
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Plot 1: Success vs Outage Volatilities
sns.countplot(x='scenario', hue='status_code', data=df, ax=axes[0], palette='Set2')
axes[0].set_title('Fig A: Request Distribution & Failure Deflection')
axes[0].set_xlabel('Tested Architectural Layout')
axes[0].set_ylabel('Total Processed Network Events')

# Plot 2: Total System Latency Footprint Comparison
sns.barplot(x='scenario', y='rtt_ms', data=df, ax=axes[1], errorbar=None, palette='Pastel1')
axes[1].set_title('Fig B: End-to-End Latency Profiles ($RTT$)')
axes[1].set_xlabel('Tested Architectural Layout')
axes[1].set_ylabel('Mean Execution Interval (ms)')

os.makedirs(output_dir, exist_ok=True)
plt.tight_layout()
plt.savefig(output_img, dpi=300)
print(f"[✓] Analytics vector completely generated and saved to: {output_img}")