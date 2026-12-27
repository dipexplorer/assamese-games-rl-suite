"""Create the data-driven figures used in the report (reads scripts/data/*, writes ../figures/*.png)."""
import json, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data"); F = os.path.join(HERE, "..", "figures")
S = json.load(open(os.path.join(D, "summary.json")))

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Liberation Serif", "TeX Gyre Termes", "Times New Roman", "DejaVu Serif"],
    "font.size": 10.5, "axes.titlesize": 11.5, "axes.labelsize": 10.5, "legend.fontsize": 9.5,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25,
    "figure.dpi": 150, "savefig.dpi": 300, "savefig.bbox": "tight"})
BLUE, RED, GREY, GREEN, ORANGE = "#1f4e9c", "#b03a2e", "#555555", "#2e7d4f", "#c77d0a"

# ---- Fig A: Maskable PPO training curve from the retained monitor log, against the random-legal reference
df = pd.read_csv(os.path.join(D, "maskable_monitor.csv"), skiprows=1)
df["steps"] = df["l"].cumsum()
win = 200
df["r_s"] = df["r"].rolling(win, min_periods=20).mean(); df["l_s"] = df["l"].rolling(win, min_periods=20).mean()
fig, ax = plt.subplots(1, 2, figsize=(10.2, 3.5))
ax[0].plot(df["steps"] / 1e6, df["r"].rolling(10, min_periods=1).mean(), color=BLUE, alpha=0.12, lw=0.6)
ax[0].plot(df["steps"] / 1e6, df["r_s"], color=BLUE, lw=1.6, label=f"Maskable PPO (moving avg., window {win})")
ax[0].axhline(S["random_legal"]["reward"], color=RED, ls="--", lw=1.3, label=f"Random-legal agent ({S['random_legal']['reward']:.1f})")
ax[0].set(xlabel="Training timesteps (millions)", ylabel="Episode reward", title="(a) Episode reward during training"); ax[0].legend(loc="lower right")
ax[1].plot(df["steps"] / 1e6, df["l_s"], color=BLUE, lw=1.6, label=f"Maskable PPO (window {win})")
ax[1].axhline(S["random_legal"]["steps"], color=RED, ls="--", lw=1.3, label=f"Random-legal agent ({S['random_legal']['steps']:.1f})")
ax[1].set(xlabel="Training timesteps (millions)", ylabel="Episode length (agent decisions)", title="(b) Episode length during training"); ax[1].legend(loc="lower right")
fig.tight_layout(); fig.savefig(os.path.join(F, "fig_maskable_training.png")); plt.close(fig)

# ---- Fig B: TensorBoard diagnostics of the final Maskable PPO run
tb = json.load(open(os.path.join(D, "maskable_tb_run12.json")))
def series(tag, neg=False):
    a = np.array(tb[tag]); return a[:, 0] / 1e6, (-a[:, 1] if neg else a[:, 1])
fig, axs = plt.subplots(2, 2, figsize=(10.2, 6.2))
panels = [("train/entropy_loss", True, "(a) Policy entropy (nats)", "Entropy"),
          ("train/approx_kl", False, "(b) Approximate KL divergence per update", "approx_kl"),
          ("train/explained_variance", False, "(c) Value-function explained variance", "Explained variance"),
          ("train/value_loss", False, "(d) Value loss", "Value loss")]
for a, (tag, neg, title, yl) in zip(axs.ravel(), panels):
    x, y = series(tag, neg); a.plot(x, y, color=BLUE, lw=1.1); a.set(title=title, xlabel="Training timesteps (millions)", ylabel=yl)
axs[0, 1].set_yscale("log")
fig.tight_layout(); fig.savefig(os.path.join(F, "fig_tb_diagnostics.png")); plt.close(fig)

# ---- Fig C: win rates -- means with 95% CI, and the spread of the 30 independent 1,000-game runs
runs = {k: [json.loads(l)["win"] for l in open(os.path.join(D, f"runs_{k}.jsonl"))] for k in ["standard", "maskable"]}
fig, ax = plt.subplots(1, 2, figsize=(10.2, 3.9), gridspec_kw={"width_ratios": [1.05, 1]})
labels = ["Opponent\nheuristic", "Standard PPO\n(+random fallback)", "Maskable PPO", "Random legal\nmoves"]
keys = ["heuristic", "standard", "maskable", "random_legal"]
vals = [S[k]["win"] for k in keys]; cis = [S[k]["win_ci"] for k in keys]
cols = [GREY, RED, BLUE, ORANGE]
ax[0].bar(range(4), vals, yerr=cis, color=cols, capsize=4, width=0.62, edgecolor="black", linewidth=0.6)
for i, v in enumerate(vals): ax[0].text(i, v + cis[i] + 0.8, f"{v:.1f}%", ha="center", fontsize=10)
ax[0].set_xticks(range(4)); ax[0].set_xticklabels(labels, fontsize=9); ax[0].set_ylim(0, 45)
ax[0].set(ylabel="Win rate of seat 0 (%)", title="(a) Mean win rate with 95% CI"); ax[0].grid(axis="x", visible=False)
rng = np.random.default_rng(0)
for i, (k, c) in enumerate([("standard", RED), ("maskable", BLUE)]):
    ax[1].scatter(i + rng.uniform(-0.12, 0.12, len(runs[k])), runs[k], s=22, color=c, alpha=0.75, edgecolor="white", lw=0.4, zorder=3)
    ax[1].hlines(np.mean(runs[k]), i - 0.28, i + 0.28, color="black", lw=1.6, zorder=4)
ax[1].axhspan(S["random_legal"]["win"] - S["random_legal"]["win_ci"], S["random_legal"]["win"] + S["random_legal"]["win_ci"], color=ORANGE, alpha=0.25, label="Random legal moves (95% CI)")
ax[1].axhspan(S["heuristic"]["win"] - S["heuristic"]["win_ci"], S["heuristic"]["win"] + S["heuristic"]["win_ci"], color=GREY, alpha=0.25, label="Opponent heuristic (95% CI)")
ax[1].scatter([0, 1], [28.90, 38.10], marker="*", s=170, color="gold", edgecolor="black", lw=0.8, zorder=5, label="Value reported on poster")
ax[1].set_xticks([0, 1]); ax[1].set_xticklabels(["Standard PPO", "Maskable PPO"]); ax[1].set_xlim(-0.6, 1.6); ax[1].set_ylim(22, 42)
ax[1].set(ylabel="Win rate per 1,000-game run (%)", title="(b) 30 independent 1,000-game runs"); ax[1].legend(loc="lower right", fontsize=8.5); ax[1].grid(axis="x", visible=False)
fig.tight_layout(); fig.savefig(os.path.join(F, "fig_winrates.png")); plt.close(fig)
print("figures written to", os.path.abspath(F))
