{
 "cells": [
  {
   "cell_type": "code",
   "execution_count": null,
   "id": "f04202f9",
   "metadata": {},
   "outputs": [
    {
     "ename": "",
     "evalue": "",
     "output_type": "error",
     "traceback": [
      "\u001b[1;31mRunning cells with 'venv (Python 3.12.5)' requires the ipykernel package.\n",
      "\u001b[1;31mInstall 'ipykernel' into the Python environment. \n",
      "\u001b[1;31mCommand: 'c:/Users/yashw/OneDrive/Desktop/DePIN/venv/Scripts/python.exe -m pip install ipykernel -U --force-reinstall'"
     ]
    }
   ],
   "source": [
    "import pandas as pd\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "\n",
    "# Load collected physical dataset\n",
    "df = pd.read_csv('../data/raw/simulation_telemetry.csv')\n",
    "\n",
    "sns.set_theme(style=\"whitegrid\")\n",
    "fig, axes = plt.subplots(1, 2, figsize=(14, 5))\n",
    "\n",
    "# Plot 1: Success vs Outage Volatilities\n",
    "sns.countplot(x='scenario', hue='status_code', data=df, ax=axes[0], palette='Set2')\n",
    "axes[0].set_title('Fig A: Request Distribution & Failure Deflection')\n",
    "axes[0].set_xlabel('Tested Architectural Layout')\n",
    "axes[0].set_ylabel('Total Processed Network Events')\n",
    "\n",
    "# Plot 2: Total System Latency Footprint Comparison\n",
    "sns.barplot(x='scenario', y='rtt_ms', data=df, ax=axes[1], errorbar=None, palette='Pastel1')\n",
    "axes[1].set_title('Fig B: End-to-End Latency Profiles ($RTT$)')\n",
    "axes[1].set_xlabel('Tested Architectural Layout')\n",
    "axes[1].set_ylabel('Mean Execution Interval (ms)')\n",
    "\n",
    "plt.tight_layout()\n",
    "plt.savefig('../data/processed/simulation_evaluation.png', dpi=300)\n",
    "print(\"[✓] Analytics vector completely generated and saved to data/processed/\")"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "venv",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "name": "python",
   "version": "3.12.5"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 5
}
