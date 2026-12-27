import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import shutil

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIGURES_DIR = os.path.join(PROJECT_ROOT, "docs", "figures")
PLOTS_DIR = os.path.join(PROJECT_ROOT, "evaluation", "kori_khel", "plots")
os.makedirs(FIGURES_DIR, exist_ok=True)

# 1. Copy koriboard.jpeg to figures/korikhel_board.jpg
src_board = os.path.join(PROJECT_ROOT, "docs", "koriboard.jpeg")
dst_board = os.path.join(FIGURES_DIR, "korikhel_board.jpg")
if os.path.exists(src_board):
    shutil.copyfile(src_board, dst_board)
    print(f"Copied: {dst_board}")

# 2. Copy ppo_vs_maskable_comparison.png
src_comp = os.path.join(PLOTS_DIR, "ppo_vs_maskable_comparison.png")
dst_comp = os.path.join(FIGURES_DIR, "ppo_vs_maskable_comparison.png")
if os.path.exists(src_comp):
    shutil.copyfile(src_comp, dst_comp)
    print(f"Copied: {dst_comp}")

# 3. Generate Individual High-DPI Curves for Poster Column 2
ppo_log_path = os.path.join(PROJECT_ROOT, "training", "kori_khel", "logs", "monitor.csv")
maskable_log_path = os.path.join(PROJECT_ROOT, "training", "kori_khel", "logs_maskable", "monitor.csv")

if os.path.exists(ppo_log_path) and os.path.exists(maskable_log_path):
    df_ppo = pd.read_csv(ppo_log_path, skiprows=1)
    df_maskable = pd.read_csv(maskable_log_path, skiprows=1)

    df_ppo['cum_timesteps'] = df_ppo['l'].cumsum()
    df_maskable['cum_timesteps'] = df_maskable['l'].cumsum()

    window = 50
    df_ppo['r_smooth'] = df_ppo['r'].rolling(window=window, min_periods=5).mean()
    df_maskable['r_smooth'] = df_maskable['r'].rolling(window=window, min_periods=5).mean()

    df_ppo['l_smooth'] = df_ppo['l'].rolling(window=window, min_periods=5).mean()
    df_maskable['l_smooth'] = df_maskable['l'].rolling(window=window, min_periods=5).mean()

    # Panel 1: Reward Curve (Window = 50)
    plt.figure(figsize=(7, 4.2))
    plt.plot(df_ppo['cum_timesteps'], df_ppo['r_smooth'], color='#e74c3c', label='Standard PPO (Unmasked)', linewidth=2.4)
    plt.plot(df_maskable['cum_timesteps'], df_maskable['r_smooth'], color='#27ae60', label='Maskable PPO (Masked)', linewidth=2.6)
    plt.title('Moving Average Episode Reward (Window=50)', fontsize=13, fontweight='bold', pad=10)
    plt.xlabel('Total Timesteps', fontsize=11, fontweight='bold')
    plt.ylabel('Episode Reward', fontsize=11, fontweight='bold')
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(fontsize=10.5, loc='upper left', framealpha=0.9)
    plt.tight_layout()
    reward_out = os.path.join(FIGURES_DIR, "reward_curve.png")
    plt.savefig(reward_out, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Generated: {reward_out}")

    # Panel 2: Episode Length Curve (Turns, Window = 50)
    plt.figure(figsize=(7, 4.2))
    plt.plot(df_ppo['cum_timesteps'], df_ppo['l_smooth'], color='#e74c3c', label='Standard PPO (Unmasked)', linewidth=2.4)
    plt.plot(df_maskable['cum_timesteps'], df_maskable['l_smooth'], color='#27ae60', label='Maskable PPO (Masked)', linewidth=2.6)
    plt.title('Moving Average Episode Length (Window=50)', fontsize=13, fontweight='bold', pad=10)
    plt.xlabel('Total Timesteps', fontsize=11, fontweight='bold')
    plt.ylabel('Episode Length (Turns)', fontsize=11, fontweight='bold')
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(fontsize=10.5, loc='upper right', framealpha=0.9)
    plt.tight_layout()
    length_out = os.path.join(FIGURES_DIR, "length_curve.png")
    plt.savefig(length_out, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Generated: {length_out}")

# 4. Generate Cowrie Roll Distribution Diagram (roll_distribution.pdf & .png)
k_values = [0, 1, 2, 3, 4, 5, 6]
from math import comb
probs = [comb(6, k) * (0.5**6) * 100 for k in k_values]
names = [
    'Mudra (12)\nBonus', 
    'Jagowa (10)\n★ Entry', 
    'Standard\n4 steps', 
    'Standard\n3 steps', 
    'Standard\n2 steps', 
    'Pochi (25)\nBonus', 
    'Standard\n6 steps'
]
colors = ['#f39c12', '#e74c3c', '#3498db', '#3498db', '#3498db', '#2ecc71', '#95a5a6']

plt.figure(figsize=(8, 3.8))
bars = plt.bar(k_values, probs, color=colors, edgecolor='black', linewidth=1.2, width=0.65)
plt.title('Stochastic Roll Model: Binomial(6, p=0.5) Outcome Probabilities', fontsize=12, fontweight='bold')
plt.xlabel('Number of Face-Down Cowries (k)', fontsize=10, fontweight='bold')
plt.ylabel('Probability (%)', fontsize=10, fontweight='bold')
plt.xticks(k_values, [f'k={k}\n{name}' for k, name in zip(k_values, names)], fontsize=8.5)
plt.ylim(0, 36)

for bar, p in zip(bars, probs):
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2.0, yval + 0.8, f'{p:.1f}%', ha='center', va='bottom', fontsize=8.5, fontweight='bold')

plt.grid(axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
roll_pdf = os.path.join(FIGURES_DIR, "roll_distribution.pdf")
roll_png = os.path.join(FIGURES_DIR, "roll_distribution.png")
plt.savefig(roll_pdf, bbox_inches='tight')
plt.savefig(roll_png, dpi=300, bbox_inches='tight')
plt.close()
print(f"Generated: {roll_pdf} and {roll_png}")

# 5. Generate 73-State MDP Map Diagram (state_map.pdf & .png)
fig, ax = plt.subplots(figsize=(8.5, 3.2))
ax.axis('off')

# Draw blocks for state abstraction
boxes = [
    ("Base (Off-Board)\nState s = 0\n(Trapped tokens)", 0.02, 0.25, 0.18, 0.55, '#fce4ec', '#c2185b'),
    ("Shared Outer Track\nStates s ∈ [1, 64]\n• 8 Safe Sanctuaries (X)\n• Opponent Captures (Khua)", 0.28, 0.25, 0.32, 0.55, '#e3f2fd', '#1976d2'),
    ("Private Corridor\nStates s ∈ [65, 72]\nSafe from captures", 0.67, 0.25, 0.16, 0.55, '#e8f5e9', '#388e3c'),
    ("Ghai (Goal)\nState s = 73\nTerminal Win", 0.88, 0.25, 0.10, 0.55, '#fff9c4', '#fbc02d')
]

for text, x, y, w, h, bg, border in boxes:
    rect = plt.Rectangle((x, y), w, h, facecolor=bg, edgecolor=border, linewidth=2, transform=ax.transAxes, zorder=2)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h/2, text, ha='center', va='center', transform=ax.transAxes, fontsize=8.5, fontweight='bold', zorder=3)

# Draw arrows
ax.annotate('', xy=(0.28, 0.52), xytext=(0.20, 0.52),
            arrowprops=dict(facecolor='#c2185b', edgecolor='#c2185b', width=2, headwidth=8), transform=ax.transAxes)
ax.text(0.24, 0.60, 'Jagowa (10)\nMandatory Entry', ha='center', va='center', transform=ax.transAxes, fontsize=7.5, fontweight='bold', color='#c2185b')

ax.annotate('', xy=(0.67, 0.52), xytext=(0.60, 0.52),
            arrowprops=dict(facecolor='#1976d2', edgecolor='#1976d2', width=2, headwidth=8), transform=ax.transAxes)
ax.text(0.635, 0.60, 'Complete\nLap', ha='center', va='center', transform=ax.transAxes, fontsize=7.5, fontweight='bold', color='#1976d2')

ax.annotate('', xy=(0.88, 0.52), xytext=(0.83, 0.52),
            arrowprops=dict(facecolor='#388e3c', edgecolor='#388e3c', width=2, headwidth=8), transform=ax.transAxes)
ax.text(0.855, 0.60, 'Exact\nSteps', ha='center', va='center', transform=ax.transAxes, fontsize=7.5, fontweight='bold', color='#388e3c')

plt.title('Kori Khel 73-State 1D Markov Decision Process (MDP) Abstraction', fontsize=12, fontweight='bold', pad=15)
plt.tight_layout()
state_pdf = os.path.join(FIGURES_DIR, "state_map.pdf")
state_png = os.path.join(FIGURES_DIR, "state_map.png")
plt.savefig(state_pdf, bbox_inches='tight')
plt.savefig(state_png, dpi=300, bbox_inches='tight')
plt.close()
print(f"Generated: {state_pdf} and {state_png}")

print("All poster figures generated successfully in docs/figures!")
