import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def generate_paper_charts(csv_path):
    df = pd.read_csv(csv_path)
    
    # 1. Latency CDF
    plt.figure(figsize=(10, 6))
    for scenario in df['scenario'].unique():
        data = df[df['scenario'] == scenario]['rtt_ms'].sort_values()
        cdf = np.linspace(0, 1, len(data))
        plt.plot(data, cdf, label=f'{scenario} CDF')
    plt.xlabel('Latency (ms)')
    plt.ylabel('Probability (CDF)')
    plt.title('Fig 1: Latency Distribution (Consistency Analysis)')
    plt.legend()
    plt.savefig('results_cdf.png')

    # 2. Success/Failure Split
    plt.figure(figsize=(8, 6))
    ct = pd.crosstab(df['scenario'], df['status'])
    ct.plot(kind='bar', stacked=True)
    plt.title('Fig 2: Success (200) vs Rate Limited (429) Counts')
    plt.savefig('results_throughput.png')

generate_paper_charts('data/raw/stress_test_results.csv')