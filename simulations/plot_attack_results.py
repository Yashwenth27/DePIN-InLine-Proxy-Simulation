import pandas as pd
import matplotlib.pyplot as plt
import os

def plot_attack_results():
    os.makedirs("simulations/figures", exist_ok=True)
    for fname, label in [("insecure_attack_results.csv", "Insecure Vault"), ("tee_attack_results.csv", "TEE Vault")]:
        df = pd.read_csv(f"simulations/{fname}")
        total = len(df)
        success = df['success'].sum()
        fail = total - success
        plt.figure(figsize=(5,5))
        plt.pie([fail, success], labels=["Failed", "Leaked"], autopct='%1.1f%%', colors=["#66b3ff", "#ff9999"])
        plt.title(f"Token Extraction Attempts: {label}")
        plt.savefig(f"simulations/figures/{fname.replace('.csv','')}_pie.png")
        plt.close()
        # Bar chart for cumulative leaks
        plt.figure(figsize=(7,4))
        df['cumulative_leaks'] = df['success'].cumsum()
        plt.plot(df['attempt'], df['cumulative_leaks'], label=label)
        plt.xlabel('Attempt #')
        plt.ylabel('Cumulative Leaks')
        plt.title(f'Cumulative Token Leaks: {label}')
        plt.legend()
        plt.savefig(f"simulations/figures/{fname.replace('.csv','')}_cumulative.png")
        plt.close()
    print("[✓] Attack simulation plots generated in simulations/figures/")

if __name__ == "__main__":
    plot_attack_results()
