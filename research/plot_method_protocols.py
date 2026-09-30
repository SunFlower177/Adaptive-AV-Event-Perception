"""Render source-indexed method schematics; no experiment or accuracy claim."""
from __future__ import annotations
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from research.artifacts import ROOT, sha256, write_json

BLUE = "#e8f1fa"
GREEN = "#e9f3ec"
RED = "#fbeee9"
GRAY = "#f2f3f5"
INK = "#263444"


def box(ax, x, y, w, h, label, color=BLUE, size=10):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.018",
                           facecolor=color, edgecolor="#67788a", linewidth=1)
    ax.add_patch(patch)
    ax.text(x + w/2, y + h/2, label, ha="center", va="center", fontsize=size, color=INK)
    return patch


def arrow(ax, points, color="#55687a", dashed=False):
    for i, (a, b) in enumerate(zip(points, points[1:])):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>" if i == len(points)-2 else "-",
                                    mutation_scale=12, linewidth=1.2, color=color,
                                    linestyle="--" if dashed else "-",
                                    shrinkA=0, shrinkB=0))


def axes_setup(ax):
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")


def main():
    causal = json.loads((ROOT / "configs/frozen/causal.json").read_text(encoding="utf-8"))
    for name in ("A4", "A5"):
        cfg = causal["configs"][name]
        if cfg["audio_window_seconds"] != 2 or cfg["candidate_window"] != 8 or cfg["verification"] != "none":
            raise ValueError("Schematic causal labels no longer match the frozen configuration")
    components = json.loads((ROOT / "configs/frozen/components.json").read_text(encoding="utf-8"))
    for name in ("A0-segment", "A1", "A2", "A3"):
        cfg = components["selections"][name]["robust"]["config"]
        if cfg["audio_window_seconds"] != 2 or cfg["verification"] != "offline":
            raise ValueError("Schematic offline labels no longer match the frozen configuration")
    output_dir = ROOT / "results/figures/method"
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = []

    def save(fig, name):
        for ext in ("png", "pdf"):
            target = output_dir / (name + "." + ext)
            fig.savefig(target, dpi=180, bbox_inches="tight")
            outputs.append({"path": target.relative_to(ROOT).as_posix(), "sha256": sha256(target)})
        plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(15, 9))
    for ax in axes:
        axes_setup(ax)
    ax = axes[0]
    ax.text(.01, .975, "A. Matched offline pipeline", fontsize=14, weight="bold", color=INK, va="top")
    xs = (.025, .23, .435, .64, .835)
    widths = (.15, .15, .15, .15, .14)
    labels = ("Complete clip\nobservations 1:T", "Frozen encoders\nsegment inputs",
              "Fusion + threshold\nA0-segment / A1 / A2 / A3",
              "Contiguous\ninterval proposals", "Offline verifier\nfinal intervals")
    for x, w, label in zip(xs, widths, labels):
        box(ax, x, .43, w, .22, label, RED if x == xs[-1] else BLUE, 9)
    for x, w, nxt in zip(xs, widths, xs[1:]):
        arrow(ax, [(x+w+.01, .54), (nxt-.01, .54)])
    box(ax, .355, .765, .285, .14, "Whole-clip candidate evidence\nfrozen encoders; fixed joint fusion", RED, 10)
    arrow(ax, [(.1, .66), (.1, .835), (.347, .835)], "#b35b47")
    arrow(ax, [(.50, .755), (.50, .66)], "#b35b47")
    arrow(ax, [(.1, .42), (.1, .31), (.905, .31), (.905, .42)], "#b35b47")
    ax.text(.505, .265, "With multiple proposals, the verifier re-encodes complete intervals; zero/one proposal bypasses it.",
            ha="center", va="top", fontsize=10, color="#9b4d3c")
    ax.text(.5, .105, "Shared segment inputs: audio [max(0, t - 2), t] and latest frame at or before t - 0.5.\n"
            "Whole-clip candidates and retrospective interval verification make the full offline pipeline noncausal.",
            ha="center", va="center", fontsize=10, color=INK)

    ax = axes[1]
    ax.text(.01, .975, "B. Strict causal pipeline", fontsize=14, weight="bold", color=INK, va="top")
    labels = ("New observations\nthrough bin t", "Two-second audio buffer\nobserved current frame",
              "Frozen encoders\ncurrent scores / features", "Causal A4 / A5\nrolling candidates W=8",
              "Emit decisions\nimmutable at t")
    for x, w, label in zip(xs, widths, labels):
        box(ax, x, .48, w, .24, label, GREEN, 9)
    for x, w, nxt in zip(xs, widths, xs[1:]):
        arrow(ax, [(x+w+.01, .60), (nxt-.01, .60)])
    box(ax, .29, .19, .49, .17,
        "Retained: audio buffer, previous embeddings, candidate window,\n"
        "and threshold state (A4: " + r"$O(C^2)$" + ", A5: " + r"$O(C)$" + ").", GRAY, 10)
    arrow(ax, [(.715, .37), (.715, .47)])
    ax.text(.5, .825, "Supplied vocabulary is fixed: categories activate or deactivate; new names are not generated.",
            ha="center", va="center", fontsize=10, color=INK)
    ax.text(.5, .075, "Each emission uses only observations 1:t. Offline interval verification is absent.\n"
            "Bounded algorithm state does not imply bounded diagnostic logs or total runtime memory.",
            ha="center", va="center", fontsize=10, color=INK)
    fig.suptitle("Information access is part of the evaluation setting", fontsize=17, color=INK)
    fig.text(.5, .015, "Fixed encoders and supplied class names throughout. A1 changes segment fusion; A2 changes threshold state; "
             "A3 combines them; A5 applies both in the causal setting.\n"
             "This schematic specifies implementation scope. It does not establish improved accuracy or unrestricted open-vocabulary generalization.",
             ha="center", fontsize=9, color=INK)
    fig.subplots_adjust(top=.93, bottom=.1, hspace=.13)
    save(fig, "information-access")

    fig, axes = plt.subplots(2, 1, figsize=(15, 9))
    for ax in axes:
        axes_setup(ax)
    ax = axes[0]
    ax.text(.01, .975, "A. Original AV2A threshold: adaptive binary feedback", fontsize=14, weight="bold", color=INK, va="top")
    xs2, widths2 = (.025, .275, .525, .775), (.20, .20, .20, .20)
    labels = (
        "Stored history\n" + r"$C_{t-1}, n_{t-1}, \tau_{t-1}$",
        "Current scores / similarity\nregularized solve and readout\n" + r"$p_t, k_t \longrightarrow \tau_t$",
        "Current decision\n" + r"$y_t=\mathbf{1}[p_t>\tau_t]$",
        "Store current history\n" + r"$p_t y_t^\top$" + " and " + r"$y_t$",
    )
    for x, w, label in zip(xs2, widths2, labels):
        box(ax, x, .41, w, .27, label, RED, 10)
    for x, w, nxt in zip(xs2, widths2, xs2[1:]):
        arrow(ax, [(x+w+.01, .545), (nxt-.01, .545)])
    arrow(ax, [(.875, .69), (.875, .825), (.125, .825), (.125, .69)], "#b35b47")
    ax.text(.5, .85, "Carry history and threshold into the next bin", ha="center", fontsize=10, color="#9b4d3c")
    ax.text(.5, .19, "A wrong decision can change the soft confusion matrix and counts, then later thresholds.\n"
            "The release already uses ridge regularization. The feedback pathway alone does not prove an accuracy failure.",
            ha="center", va="center", fontsize=10, color=INK)

    ax = axes[1]
    ax.text(.01, .98, "B. Bounded threshold: fixed-anchor score evidence", fontsize=14, weight="bold", color=INK, va="top")
    box(ax, .02, .40, .19, .23, "Prior score-evidence state\n" + r"$m_{t-1}$", GREEN, 10)
    box(ax, .265, .40, .26, .23, "Read threshold before update\n" + r"$\tau_t=\mathrm{clip}_{[0.05,0.95]}(\tau_0-\Delta k_t m_{t-1})$", GREEN, 10)
    box(ax, .575, .40, .15, .23, "Current decision\n" + r"$y_t=\mathbf{1}[p_t>\tau_t]$", BLUE, 10)
    box(ax, .775, .35, .21, .32, "Update score-evidence state\n"
        + r"$m_t=(1-\eta)k_t m_{t-1}$" + "\n" + r"$+\eta g_t e_t$"
        + "\ncarry to next bin", GREEN, 10)
    box(ax, .295, .765, .665, .12, "Current scores, gates and similarity: "
        + r"$p_t, g_t, k_t$" + "; fixed-anchor evidence "
        + r"$e_t=\mathrm{clip}_{[-1,1]}((p_t-\tau_0)/0.25)$", GRAY, 10)
    arrow(ax, [(.22, .515), (.255, .515)])
    arrow(ax, [(.535, .515), (.565, .515)])
    arrow(ax, [(.395, .755), (.395, .64)])
    arrow(ax, [(.65, .755), (.65, .64)])
    arrow(ax, [(.88, .755), (.88, .68)])
    arrow(ax, [(.115, .39), (.115, .25), (.88, .25), (.88, .34)])
    ax.text(.475, .27, "Previous state enters retention", ha="center", fontsize=10, color=INK)
    ax.text(.5, .095, "The adaptive binary decision is absent from the state update. Readout uses the previous state.\n"
            "State boundedness and contraction under identical future inputs do not guarantee correctness or finite decision recovery.",
            ha="center", va="center", fontsize=10, color=INK)
    fig.suptitle("Readout and memory update are separate operations", fontsize=17, color=INK)
    fig.text(.5, .015, "One head is shown. Candidate admissibility and known observation availability constrain emitted decisions.\n"
             "Full equations, per-head similarities, gates, initialization and causal state semantics are specified in thesis_method.md.",
             ha="center", fontsize=9, color=INK)
    fig.subplots_adjust(top=.93, bottom=.1, hspace=.17)
    save(fig, "threshold-update-order")

    sources = ("research/engine.py", "research/streaming.py", "research/temporal.py",
               "research/features.py", "research/causal_features.py",
               "configs/frozen/components.json", "configs/frozen/causal.json")
    report = {"generator_sha256": sha256(__file__), "source_sha256": {s: sha256(ROOT/s) for s in sources},
              "frozen_window_and_verification_labels_verified": True,
              "outputs": outputs, "new_experiment": False, "new_statistical_inference": False,
              "scope": "Source-indexed schematic of the implemented matched offline, strict causal and threshold-state protocols.",
              "limits": ["Not evidence of efficacy or an unrestricted open-vocabulary discovery claim",
                         "All declared state/admissibility details remain in the complete equations and code",
                         "The historical A0-release pipeline is not substituted for the matched A0-segment diagram"]}
    target = ROOT / "results/processed/method-schematics-20260930.json"
    write_json(target, report)
    print(json.dumps({"index": str(target), "outputs": outputs}), flush=True)


if __name__ == "__main__":
    main()
