import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

def generate_all_charts(csv_file):
    df = pd.read_csv(csv_file)
    # Clean up: ensure numeric columns
    for col in ["rtt_ms", "X-Swap-Latency-Ms", "X-Total-Latency-Ms"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    os.makedirs("notebooks/figures", exist_ok=True)

    # 1. Success/Failure Pie Chart (per scenario)
    for scenario in df["scenario"].unique():
        counts = df[df["scenario"] == scenario]["status"].value_counts()
        plt.figure(figsize=(5,5))
        plt.pie(counts, labels=counts.index, autopct='%1.1f%%', startangle=90)
        plt.title(f"{scenario} Success/Failure Distribution")
        plt.savefig(f"notebooks/figures/{scenario}_pie.png")
        plt.close()

    # 2. Bar: Success/Failure Count by Scenario
    plt.figure(figsize=(8,6))
    sns.countplot(data=df, x='scenario', hue='status')
    plt.title('Request Success vs Failure Count')
    plt.savefig('notebooks/figures/status_bar.png')
    plt.close()

    # 3. Boxplot: RTT by Scenario
    plt.figure(figsize=(8,6))
    sns.boxplot(x='scenario', y='rtt_ms', data=df)
    plt.title('RTT Distribution by Scenario')
    plt.savefig('notebooks/figures/rtt_boxplot.png')
    plt.close()

    # 4. Line: Latency over Requests (per scenario)
    for scenario in df["scenario"].unique():
        plt.figure(figsize=(10,5))
        sub = df[df["scenario"] == scenario].reset_index()
        plt.plot(sub.index, sub["rtt_ms"], label="RTT (ms)")
        if "X-Total-Latency-Ms" in sub.columns:
            plt.plot(sub.index, sub["X-Total-Latency-Ms"], label="Total Latency (ms)")
        if "X-Swap-Latency-Ms" in sub.columns:
            plt.plot(sub.index, sub["X-Swap-Latency-Ms"], label="Swap Latency (ms)")
        plt.legend()
        plt.title(f"Latency over Requests: {scenario}")
        plt.xlabel("Request #")
        plt.ylabel("Latency (ms)")
        plt.savefig(f"notebooks/figures/{scenario}_latency_line.png")
        plt.close()

    # 5. Bar: Average Latency by Scenario
    plt.figure(figsize=(8,6))
    avg = df.groupby('scenario')[['rtt_ms','X-Total-Latency-Ms','X-Swap-Latency-Ms']].mean().reset_index()
    avg.plot(x='scenario', kind='bar', ax=plt.gca())
    plt.title('Average Latency Metrics by Scenario')
    plt.ylabel('ms')
    plt.savefig('notebooks/figures/avg_latency_bar.png')
    plt.close()

    # 6. Stacked Bar: Latency Decomposition (DePIN only)
    if 'DePIN' in df['scenario'].values:
        depin = df[df['scenario']=='DePIN']
        if not depin.empty:
            depin['Net_Latency'] = depin['X-Total-Latency-Ms'] - depin['X-Swap-Latency-Ms']
            means = depin[['X-Swap-Latency-Ms','Net_Latency']].mean()
            plt.figure(figsize=(6,6))
            plt.bar(['DePIN'], [means['X-Swap-Latency-Ms']], label='Swap Latency')
            plt.bar(['DePIN'], [means['Net_Latency']], bottom=[means['X-Swap-Latency-Ms']], label='Net Latency')
            plt.title('DePIN Latency Decomposition (Mean)')
            plt.ylabel('ms')
            plt.legend()
            plt.savefig('notebooks/figures/depin_latency_decomposition.png')
            plt.close()

    print("[✓] All diagrams generated in notebooks/figures/")

if __name__ == "__main__":
    generate_all_charts("data/raw/stress_test_results.csv")
