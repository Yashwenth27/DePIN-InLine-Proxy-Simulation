import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def plot_latency_breakdown(csv_file):
    df = pd.read_csv(csv_file)
    
    # 1. Plot Success/Failure Distribution (Works with your current data)
    plt.figure(figsize=(8, 6))
    sns.countplot(data=df, x='scenario', hue='status')
    plt.title('Request Success vs Failure Distribution')
    plt.savefig('status_distribution.png')
    
    # 2. Plot Latency (Only if columns exist)
    if 'X-Total-Latency-Ms' in df.columns:
        df['Net_Latency'] = df['X-Total-Latency-Ms'] - df['X-Swap-Latency-Ms'].fillna(0)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        df.groupby('scenario')[['X-Swap-Latency-Ms', 'Net_Latency']].mean().plot(kind='bar', stacked=True, ax=ax)
        plt.title('Latency Decomposition')
        plt.savefig('latency_decomposition.png')
    else:
        print("Warning: Advanced latency columns not found. Run the proxy longer with the new logging logic.")
        # Fallback to simple RTT plot
        plt.figure(figsize=(8, 6))
        sns.boxplot(x='scenario', y='rtt_ms', data=df)
        plt.title('RTT Distribution by Scenario')
        plt.savefig('rtt_distribution.png')

plot_latency_breakdown('data/raw/stress_test_results.csv')