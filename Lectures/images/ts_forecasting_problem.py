import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.family"] = "serif"
plt.rcParams["axes.spines.right"] = False
plt.rcParams["axes.spines.top"] = False

OBSERVED, FORECAST, UNKNOWN = "#2F357C", "#E69B00", "#CCCCCC"

np.random.seed(7)
T = 18
H = 7

t_all = np.arange(T + H)
ts = (1.6 * np.sin(t_all * 0.38)
      + 0.5 * np.cos(t_all * 0.70 + 1.1)
      + np.cumsum(np.random.randn(T + H) * 0.05))
ts = (ts - ts.mean()) / ts.std() * 0.82

np.random.seed(13)
ts_pred = ts[T:] + np.cumsum(np.random.randn(H) * 0.05)

x_hist = np.arange(T)
x_fore = np.arange(T, T + H)

fig, axes = plt.subplots(1, 2, figsize=(13, 4.2), sharey=True)
titles = ["One step ahead ($h = 1$)", "Multi-step horizon ($h > 1$)"]

for ax, title, h in zip(axes, titles, [1, H]):
    ax.plot(x_hist, ts[:T], "o-", color=OBSERVED, lw=1.8, ms=7, label="Observed")
    ax.plot(x_fore, ts[T:], "o", color=UNKNOWN, ms=7, label="Unknown future")
    ax.plot(np.arange(T - 1, T + h), [ts[T - 1], *ts_pred[:h]], "--", color=FORECAST, lw=1.8)
    ax.plot(x_fore[:h], ts_pred[:h], "o", color=FORECAST, ms=10 if h == 1 else 7, label="Forecast")
    ax.axvline(T - 1, color="black", lw=1.4, ls="--", zorder=0)
    ax.text(T - 1.35, 1.72, "$t$ (now)", ha="right", va="top", fontsize=15)
    ax.set_title(title, fontsize=18, pad=8)
    ax.set_xlabel("Time", fontsize=15)
    ax.set_xlim(-1, T + H)
    ax.set_ylim(-2.05, 1.75)
    ax.set_xticks([])
    ax.set_yticks([])

axes[0].text(T - 0.4, ts_pred[0] + 0.25, "$t+1$", color=FORECAST, fontsize=16)
axes[0].legend(loc="lower left", frameon=False, fontsize=14)

axes[1].annotate("", xy=(T + H - 1, -1.8), xytext=(T, -1.8),
                 arrowprops=dict(arrowstyle="<->", lw=1.4))
axes[1].text(T + (H - 1) / 2, -1.7, "$h$ steps", ha="center", fontsize=15)

fig.tight_layout(w_pad=6)
plt.savefig("ts_forecasting_problem.png", dpi=300, bbox_inches="tight")
