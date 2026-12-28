import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

plt.rcParams["font.family"] = "serif"

COLOURS = {"A": "#2F357C", "B": "#E69B00", "C": "#BF3729"}
MODEL_COLOUR = "#9D9CD5"
N, PAST = 60, 40


def make_series():
    series = {}
    params = {"A": (0, 0.9, 0.0), "B": (3, 1.3, 1.0), "C": (7, 0.6, 2.2)}
    for k, (seed, freq, phase) in params.items():
        rng = np.random.RandomState(seed)
        t = np.linspace(0, 4 * np.pi, N)
        ts = np.sin(t * freq + phase) + rng.randn(N) * 0.1 + np.cumsum(rng.randn(N) * 0.012)
        series[k] = 0.12 + 0.76 * (ts - ts.min()) / (ts.max() - ts.min())
    return series


TS = make_series()
BOX_W, MODEL_W, MODEL_H = 0.25, 0.19, 0.18
IN_X, MODEL_X, OUT_X, MID_Y = 0.20, 0.50, 0.80, 0.50
HEIGHTS = {1: 0.27, 3: 0.18}
CENTRES = {1: [MID_Y], 3: [0.77, MID_Y, 0.23]}


def draw_box(ax, cx, cy, height, key, is_output):
    left, bottom = cx - BOX_W / 2, cy - height / 2
    ax.add_patch(Rectangle((left, bottom), BOX_W, height, fc="white", ec="black", lw=1.3))
    xs = left + BOX_W * np.linspace(0.06, 0.94, N)
    ys = bottom + height * TS[key]
    past, future = slice(0, PAST + 1), slice(PAST, N)
    if is_output:
        ax.plot(xs[past], ys[past], color="#CCCCCC", lw=1.5)
        ax.plot(xs[future], ys[future], color=COLOURS[key], lw=2.3, ls=(0, (4, 2)))
    else:
        ax.plot(xs[past], ys[past], color=COLOURS[key], lw=2.3)
        ax.plot(xs[future], ys[future], color="#CCCCCC", lw=1.5)
    ax.plot([xs[PAST]] * 2, [bottom + 0.06 * height, bottom + 0.94 * height],
            color="#888888", lw=1, ls=":")
    side = 1 if is_output else -1
    ax.text(cx + side * (BOX_W / 2 + 0.035), cy, key, color=COLOURS[key],
            fontsize=17, ha="center", va="center")


def draw_arrow(ax, start, end):
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="->", lw=1.4, mutation_scale=16, shrinkA=2, shrinkB=2))


scenarios = [
    ("Local univariate model", "A", "A"),
    ("Global univariate model", "ABC", "A"),
    ("Multivariate model", "ABC", "ABC"),
]

fig, axes = plt.subplots(1, 3, figsize=(15, 5.2))

for ax, (title, inputs, outputs) in zip(axes, scenarios):
    ax.set_xlim(0, 1)
    ax.set_ylim(0.1, 0.9)
    ax.axis("off")
    ax.set_title(title, fontsize=19, pad=10)
    for key, cy in zip(inputs, CENTRES[len(inputs)]):
        draw_box(ax, IN_X, cy, HEIGHTS[len(inputs)], key, is_output=False)
        draw_arrow(ax, (IN_X + BOX_W / 2, cy), (MODEL_X - MODEL_W / 2, MID_Y))
    ax.add_patch(Rectangle((MODEL_X - MODEL_W / 2, MID_Y - MODEL_H / 2), MODEL_W, MODEL_H,
                           fc=MODEL_COLOUR))
    ax.text(MODEL_X, MID_Y, "Model", fontsize=15, ha="center", va="center")
    for key, cy in zip(outputs, CENTRES[len(outputs)]):
        draw_box(ax, OUT_X, cy, HEIGHTS[len(outputs)], key, is_output=True)
        draw_arrow(ax, (MODEL_X + MODEL_W / 2, MID_Y), (OUT_X - BOX_W / 2, cy))

fig.legend(handles=[Line2D([], [], color="black", lw=2, label="Observed history"),
                    Line2D([], [], color="black", lw=2, ls=(0, (4, 2)), label="Forecast")],
           loc="lower center", ncol=2, fontsize=15, frameon=False)
fig.tight_layout(rect=[0, 0.09, 1, 1])
plt.savefig("ts_forecasting_types.png", dpi=300, bbox_inches="tight")
