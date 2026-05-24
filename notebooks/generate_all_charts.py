import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

def generate_all_charts(csv_file):
    df = pd.read_csv(csv_file)
    # --- DePIN No-Failure Advantage Charts ---
    # Filter out 429s for latency-focused plots
    df_success = df[df['status'] == 200]
    baseline_success = df_success[df_success['scenario'] == 'Baseline']
    depin_success = df_success[df_success['scenario'] == 'DePIN']

    # 12. Line: Success/Failure per Request (Dynamic)
    plt.figure(figsize=(12,4))
    plt.plot((df[df['scenario']=='Baseline']['status'] == 200).astype(int).reset_index(drop=True), label='Baseline', alpha=0.7)
    plt.plot((df[df['scenario']=='DePIN']['status'] == 200).astype(int).reset_index(drop=True), label='DePIN', alpha=0.7)
    plt.title('Success (1) / Failure (0) per Request')
    plt.xlabel('Request #')
    plt.ylabel('Success (1) / Failure (0)')
    plt.legend()
    plt.savefig('notebooks/figures/success_per_request_line.png')
    plt.close()

    # 13. Rolling Success Rate (window=10)
    for scenario in ['Baseline', 'DePIN']:
        arr = (df[df['scenario']==scenario]['status'] == 200).astype(int).reset_index(drop=True)
        roll = arr.rolling(window=10, min_periods=1).mean()
        plt.plot(roll, label=scenario)
    plt.title('Rolling Success Rate (Window=10)')
    plt.xlabel('Request #')
    plt.ylabel('Success Rate')
    plt.legend()
    plt.savefig('notebooks/figures/rolling_success_rate.png')
    plt.close()

    # 14. Bar: Total Success vs Failure (absolute count)
    plt.figure(figsize=(7,5))
    counts = df.groupby(['scenario','status']).size().unstack(fill_value=0)
    counts.plot(kind='bar', stacked=True, ax=plt.gca())
    plt.title('Total Success vs Failure Count')
    plt.ylabel('Count')
    plt.savefig('notebooks/figures/total_success_failure_bar.png')
    plt.close()

    # 15. Boxplot: RTT (Success Only, 429s excluded)
    plt.figure(figsize=(8,6))
    sns.boxplot(x='scenario', y='rtt_ms', data=df_success)
    plt.title('RTT Distribution by Scenario (Success Only)')
    plt.savefig('notebooks/figures/rtt_boxplot_success_only.png')
    plt.close()

    # 16. Line: Cumulative Success Count per Scenario
    plt.figure(figsize=(10,5))
    for scenario in ['Baseline', 'DePIN']:
        arr = (df[df['scenario']==scenario]['status'] == 200).astype(int).reset_index(drop=True)
        plt.plot(arr.cumsum(), label=scenario)
    plt.title('Cumulative Success Count per Scenario')
    plt.xlabel('Request #')
    plt.ylabel('Cumulative Successes')
    plt.legend()
    plt.savefig('notebooks/figures/cumulative_success_count.png')
    plt.close()
    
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

    # --- Additional Diagrams for Research Paper ---
    # 7. Stacked Bar: All Latency Components (DePIN)
    if 'DePIN' in df['scenario'].values and 'X-Server-Latency-Ms' in df.columns and 'X-Proxy-Processing-Ms' in df.columns:
        depin = df[df['scenario']=='DePIN']
        if not depin.empty:
            means = depin[['X-Swap-Latency-Ms','X-Server-Latency-Ms','X-Proxy-Processing-Ms']].mean()
            plt.figure(figsize=(7,6))
            plt.bar(['DePIN'], [means['X-Swap-Latency-Ms']], label='Swap Latency')
            plt.bar(['DePIN'], [means['X-Server-Latency-Ms']], bottom=[means['X-Swap-Latency-Ms']], label='Server Latency')
            plt.bar(['DePIN'], [means['X-Proxy-Processing-Ms']], bottom=[means['X-Swap-Latency-Ms']+means['X-Server-Latency-Ms']], label='Proxy Processing')
            plt.title('DePIN Latency Component Decomposition (Mean)')
            plt.ylabel('ms')
            plt.legend()
            plt.savefig('notebooks/figures/depin_latency_components_stacked.png')
            plt.close()

    # 8. Histogram: RTT, Total, Swap, Server, Proxy Processing
    for col in ['rtt_ms', 'X-Total-Latency-Ms', 'X-Swap-Latency-Ms', 'X-Server-Latency-Ms', 'X-Proxy-Processing-Ms']:
        if col in df.columns:
            plt.figure(figsize=(8,5))
            for scenario in df['scenario'].unique():
                sns.histplot(df[df['scenario']==scenario][col], kde=True, label=scenario, bins=30, alpha=0.5)
            plt.title(f'Histogram of {col}')
            plt.xlabel(col)
            plt.ylabel('Count')
            plt.legend()
            plt.savefig(f'notebooks/figures/hist_{col}.png')
            plt.close()

    # 9. Scatter Plot: RTT vs Total Latency (DePIN)
    if 'DePIN' in df['scenario'].values and 'X-Total-Latency-Ms' in df.columns:
        depin = df[df['scenario']=='DePIN']
        plt.figure(figsize=(7,5))
        plt.scatter(depin['X-Total-Latency-Ms'], depin['rtt_ms'], alpha=0.6)
        plt.xlabel('Total Latency (ms)')
        plt.ylabel('RTT (ms)')
        plt.title('RTT vs Total Latency (DePIN)')
        plt.savefig('notebooks/figures/scatter_rtt_vs_total_depin.png')
        plt.close()

    # 10. CDF: RTT and Total Latency
    for col in ['rtt_ms', 'X-Total-Latency-Ms']:
        if col in df.columns:
            plt.figure(figsize=(8,5))
            for scenario in df['scenario'].unique():
                data = df[df['scenario']==scenario][col].dropna().sort_values()
                y = np.arange(1, len(data)+1) / len(data)
                plt.plot(data, y, label=scenario)
            plt.title(f'Cumulative Distribution Function of {col}')
            plt.xlabel(col)
            plt.ylabel('CDF')
            plt.legend()
            plt.savefig(f'notebooks/figures/cdf_{col}.png')
            plt.close()

    # 11. Correlation Heatmap (DePIN)
    if 'DePIN' in df['scenario'].values:
        depin = df[df['scenario']=='DePIN'][['rtt_ms','X-Total-Latency-Ms','X-Swap-Latency-Ms','X-Server-Latency-Ms','X-Proxy-Processing-Ms']]
        corr = depin.corr()
        plt.figure(figsize=(7,6))
        sns.heatmap(corr, annot=True, cmap='coolwarm', fmt='.2f')
        plt.title('Correlation Heatmap (DePIN)')
        plt.savefig('notebooks/figures/corr_heatmap_depin.png')
        plt.close()

if __name__ == "__main__":
    generate_all_charts("data/raw/stress_test_results.csv")
