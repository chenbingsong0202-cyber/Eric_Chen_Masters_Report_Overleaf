"""Rebuild the trench figure and CSVs from both original Nanosurf NHF files.

Usage: python analysis/analyze_trenches.py path_to_nhf_directory
Requires h5py, numpy and matplotlib. Run from the source archive directory.
"""
import argparse
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.patheffects as effects
from matplotlib.ticker import MultipleLocator

X = (np.arange(200) + .5) * .125
Y = (np.arange(200) + .5) * .4
SHOULDERS = (X <= 4) | (X >= 20)
NEAR_BOTTOM = .05
WIDTH_LEVEL = -.20
CUTS = {"A": (20, "#007887"), "B": (193, "#6c3baf")}
# The stock Gwyddion 2.67 Gold gradient (data/gradients/Gold).
GOLD = LinearSegmentedColormap.from_list(
    "Gwyddion Gold", [(0., (0., 0., 0.)), (.333333, (.345098, .109804, 0.)),
                      (.666667, (.737255, .501961, 0.)), (1., (.988235, .988235, .501961))],
    N=256,
)


def read_maps(folder):
    import h5py
    maps = {}
    for n in (1, 2):
        with h5py.File(folder / f"2026-11-11_{n}.nhf") as f:
            for d, seg in (("Forward", "subgroup_0000"), ("Reverse", "subgroup_0001")):
                grp = f[f"group_0000/{seg}"]
                unit = grp["dataset_0018"].attrs["signal_unit"]
                if isinstance(unit, bytes):
                    unit = unit.decode()
                if unit != "meter (m)" or tuple(grp.attrs["rect_axis_size"]) != (200, 200):
                    raise ValueError(f"Unexpected topography unit or shape in scan {n}")
                maps[n, d] = np.asarray(grp["dataset_0018"]).reshape(200, 200) * 1e6
    return maps


def reduce_line(z):
    h = z - np.polyval(np.polyfit(X[SHOULDERS], z[SHOULDERS], 1), X)
    m = int(np.argmin(h))
    start = end = m
    while start > 0 and h[start - 1] <= h[m] + NEAR_BOTTOM:
        start -= 1
    while end + 1 < len(h) and h[end + 1] <= h[m] + NEAR_BOTTOM:
        end += 1
    lo = hi = m
    while lo > 0 and h[lo] < WIDTH_LEVEL:
        lo -= 1
    while hi + 1 < len(h) and h[hi] < WIDTH_LEVEL:
        hi += 1
    xl = np.interp(WIDTH_LEVEL, h[lo:lo + 2][::-1], X[lo:lo + 2][::-1])
    xr = np.interp(WIDTH_LEVEL, h[hi - 1:hi + 1], X[hi - 1:hi + 1])
    return h, float(xr - xl), float(-np.median(h[start:end + 1])), start, end


def make_figure(maps, out, review_cut_b_legend=False):
    by_row = {key: [reduce_line(row) for row in a] for key, a in maps.items()}
    paired = list(zip(by_row[1, "Forward"], by_row[1, "Reverse"]))
    ref = np.median([f[2] for f, b in paired
                     if min(f[4]-f[3]+1, b[4]-b[3]+1) >= 4 and abs(f[2]-b[2]) <= .05])
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8.2, "axes.labelsize": 8.5,
        "axes.titlesize": 9.3, "axes.titleweight": "bold", "pdf.fonttype": 42,
        "axes.linewidth": .6, "xtick.major.width": .65, "ytick.major.width": .65,
        "xtick.major.size": 3, "ytick.major.size": 3, "axes.unicode_minus": True,
    })
    fig = plt.figure(figsize=(6.5, 4.43))
    map_y, map_h = .209, .689
    map_w = map_h * 4.43 / 6.5 * 25 / 80
    for i, x0 in [(1, .092), (2, .279)]:
        ax = fig.add_axes([x0, map_y, map_w, map_h])
        heights = np.array([row[0] for row in by_row[i, "Forward"]])
        im = ax.imshow(heights, origin="lower", extent=[0, 25, 0, 80], cmap=GOLD,
                       vmin=-1.70, vmax=.04, interpolation="nearest", aspect="equal")
        ax.set_title(f"Scan {i}", pad=7)
        ax.set_xlabel("X (µm)", labelpad=2)
        ax.set_xticks([0, 12.5, 25], ["0", "12.5", "25"])
        ax.set_yticks([0, 20, 40, 60, 80])
        if i == 1:
            ax.set_ylabel("Y (µm)", labelpad=2)
            for k, (row, col) in CUTS.items():
                yy = Y[row]
                ax.hlines(yy, 5.8, 18.2, color=col, linewidth=1.6,
                          path_effects=[effects.Stroke(linewidth=2.65, foreground="white"), effects.Normal()])
                # Position the letters away from the scan boundary at the two extremes.
                ty = yy + (2.9 if k == "A" else -2.9)
                ax.text(2.9, ty, k, color=col, va="center", ha="center",
                        fontweight="bold", fontsize=8.6,
                        bbox=dict(boxstyle="round,pad=.15", fc="white", ec=col, lw=.55))
        else:
            ax.tick_params(axis="y", labelleft=False)
    cax = fig.add_axes([.105, .074, .316, .025])
    cbar = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[-1.5, -1, -.5, 0])
    cbar.ax.set_xlabel("Height relative to top surface (µm)", labelpad=2)
    cbar.ax.tick_params(pad=1.5, labelsize=7.7)

    for k, (y, col) in CUTS.items():
        aa = k == "A"
        ax = fig.add_axes([.554, .589 if aa else .165, .424, .309])
        f, b = [by_row[1, d][y] for d in ("Forward", "Reverse")]
        ax.axhline(-ref, color="#777777", linewidth=.74, ls=(0, (2, 2)), zorder=0)
        ax.axhline(0, color="#808080", linewidth=.55, alpha=.55, zorder=0)
        ax.plot(X, f[0], c=col, lw=1.3, label="Forward", zorder=3)
        ax.plot(X, b[0], c="#25282b", lw=.82, ls=(0, (3.1, 2)), label="Reverse", zorder=4)
        ix = np.arange(f[3], f[4]+1)
        if aa:
            ax.scatter(X[ix], f[0][ix], s=10, c=col, edgecolor="white", linewidth=.38, zorder=5)
            ax.annotate("Resolved floor", (X[ix].mean(), f[0][ix].mean()), (12.0, -.57),
                        fontsize=7.75, color=col, ha="center",
                        arrowprops={"arrowstyle":"-", "color":col, "lw":.65})
        else:
            ax.scatter(X[ix], f[0][ix], s=22, c=col, edgecolor="white", linewidth=.5, zorder=5)
            ax.annotate("One near-bottom pixel", (X[ix][0], f[0][ix][0]), (7.0, -1.39),
                        fontsize=7.75, color=col, ha="left",
                        arrowprops={"arrowstyle":"-", "color":col, "lw":.65})
            ax.text(17.95, -1.58, "Floor reference", ha="right", va="bottom", fontsize=7, color="#555555")
        ax.set_title(f"{k}   {'Resolved floor' if aa else 'Early turnback'}", color=col, loc="left", pad=6)
        ax.set_ylim(-1.85, .16)
        ax.set_xlim(6, 18)
        ax.set_xticks([6, 9, 12, 15, 18])
        ax.set_yticks([0, -.5, -1., -1.5])
        ax.set_ylabel("Relative height (µm)", labelpad=2)
        legend = ax.legend(loc="lower left", bbox_to_anchor=(.012,.312 if aa else .41),
                           borderpad=.0, frameon=False, handlelength=2.5, labelspacing=.30,
                           fontsize=7.1, ncol=1, columnspacing=.9, handletextpad=.42)
        if not aa:
            if review_cut_b_legend:
                for label in legend.get_texts():
                    label.set_text(label.get_text().upper())
                    label.set_color("red")
            ax.set_xlabel("X (µm)", labelpad=2)
    fig.savefig(out / "figures" / "trench_access_nhf.pdf", dpi=300)
    plt.close(fig)
    return by_row, ref


def write_csv(by_row, out):
    with (out / "analysis" / "trench_line_metrics.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["scan", "direction", "line_y_um", "apparent_width_0p20um_um",
                    "apparent_depth_um", "consecutive_near_bottom_pixels"])
        for (i, d), rows in by_row.items():
            for y, (_, wi, h, lo, hi) in zip(Y, rows):
                w.writerow([i, d, f"{y:.1f}", f"{wi:.6f}", f"{h:.6f}", hi-lo+1])
    with (out / "analysis" / "trench_selected_profiles.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["cut", "direction", "x_um", "line_y_um", "relative_height_um", "near_bottom_pixel"])
        for key, (j, _) in CUTS.items():
            for d in ("Forward", "Reverse"):
                h, _, _, lo, hi = by_row[1, d][j]
                for i, (x,z) in enumerate(zip(X,h)):
                    w.writerow([key, d, f"{x:.4f}", f"{Y[j]:.1f}", f"{z:.6f}", int(lo<=i<=hi)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nhf_dir", type=Path)
    parser.add_argument("--review-cut-b-legend", action="store_true",
                        help="Mark the new Cut B legend in red uppercase for review")
    args = parser.parse_args()
    out = Path(__file__).resolve().parents[1]
    rows, ref = make_figure(read_maps(args.nhf_dir), out, args.review_cut_b_legend)
    write_csv(rows, out)
    print(f"Scan 1 plateau reference: {ref:.4f} µm")
