"""Pass-or-run predictor for defensive coordinators (MGIS 355 Project 2).
The model is trained in model.ipynb and loaded here; this script never retrains."""
import numpy as np
import pandas as pd
import streamlit as st
import joblib
import matplotlib.pyplot as plt
from pathlib import Path

HERE = Path(__file__).resolve().parent  # files are found next to app.py, wherever it is launched from

st.set_page_config(page_title="Pass or Run?", page_icon="🏈", layout="centered")


@st.cache_resource
def load_bundle():
    return joblib.load(HERE / "model.joblib")


@st.cache_data
def load_test():
    return pd.read_csv(r"C:\Users\gallo\OneDrive - rit.edu\Documents\Business Intelligence\Labs\data\test_predictions.csv")
    


@st.cache_data
def load_train():
    return pd.read_csv(r"C:\Users\gallo\OneDrive - rit.edu\Documents\Business Intelligence\Labs\data\train_situations.csv")


B = load_bundle()
MODEL, FEATURES = B["model"], B["features"]
R = B["train_ranges"]
COST_FN, COST_FP = B["cost_fn"], B["cost_fp"]
THRESH = float(B["threshold"])
BASE = B["baseline"]
PLAYS_PER_DEFENSE_GAME = 61 

ORD = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}

st.title("Pass or Run?")
st.markdown(
    "**For a defensive coordinator choosing a coverage and front before the snap: "
    "how likely is it that the offense is about to pass, and which look should you "
    "call?**"
)
tab_pred, tab_good, tab_limits = st.tabs(["Predict a play", "How good is this?", "When not to trust it"])

#Tab 1 (Predict a play)
with tab_pred:
    st.subheader("Describe the situation")
    c1, c2 = st.columns(2)
    down = c1.selectbox("Down", [1, 2, 3, 4], index=2, format_func=lambda d: ORD[d])
    ydstogo = c2.number_input("Yards to go", int(R["ydstogo"][0]), int(R["ydstogo"][1]), 7)
    yardline = c1.number_input("Yards from the opponent's end zone", int(R["yardline_100"][0]), int(R["yardline_100"][1]), 55)
    score = c2.number_input("Offense's lead (negative = trailing)", int(R["score_differential"][0]),
                            int(R["score_differential"][1]), 0)
    qtr = c1.selectbox("Quarter", [1, 2, 3, 4, 5], index=3, format_func=lambda q: "OT" if q == 5 else f"Q{q}")
    cap = 600 if qtr == 5 else 900
    mm = c2.number_input("Minutes left in the quarter", 0, cap // 60, 6 if qtr != 5 else 5)
    ss = c1.number_input("Seconds", 0, 59, 0)
    to_o = c2.selectbox("Offense timeouts left", [0, 1, 2, 3], index=3)
    to_d = c1.selectbox("Defense timeouts left", [0, 1, 2, 3], index=3)
    spread = c2.number_input("Pregame spread, offense's view (+ = offense favored)",
                             float(R["posteam_spread"][0]), float(R["posteam_spread"][1]), 0.0, step=0.5)
    total = c1.number_input("Pregame over/under", float(R["total_line"][0]), float(R["total_line"][1]), 45.0, step=0.5)

    secs_q = int(mm) * 60 + int(ss)
    problems = []
    if ydstogo > yardline:
        problems.append("Yards to go cannot exceed the distance to the end zone.")
    if secs_q < 1 or secs_q > cap:
        problems.append(f"Clock must be between 0:01 and {cap // 60}:00 in this quarter.")

    if problems:
        for p in problems:
            st.error(p)
    else:
        if qtr == 5:
            game_secs, half_secs = secs_q, secs_q
        else:
            game_secs = (4 - qtr) * 900 + secs_q
            half_secs = (900 if qtr in (1, 3) else 0) + secs_q
        row = pd.DataFrame([{
            "down": down, "ydstogo": ydstogo, "yardline_100": yardline, "score_differential": score, "qtr": qtr,
            "game_seconds_remaining": game_secs, "half_seconds_remaining": half_secs,
            "posteam_timeouts_remaining": to_o, "defteam_timeouts_remaining": to_d,
            "posteam_spread": spread, "total_line": total}])[FEATURES]
        p_pass = float(MODEL.predict_proba(row)[0, 1])

        st.divider()
        m1, m2 = st.columns(2)
        m1.metric("Chance of a pass", f"{p_pass:.0%}")
        if p_pass >= THRESH:
            m2.metric("Recommended Scheme", "Pass")
            st.success(f"At the {THRESH:.0%} cutoff, play a **pass-oriented** defensive scheme.")
        else:
            m2.metric("Recommended Scheme", "Run")
            st.warning(f"Below the {THRESH:.0%} cutoff, play a **run-oriented** defensive scheme.")

        train = load_train()
        sim = train[(train.down == down) & (train.ydstogo.between(ydstogo - 2, ydstogo + 2))
                    & (train.yardline_100.between(yardline - 10, yardline + 10))]
        sentence = (f"On {ORD[down]}-and-{ydstogo} from {yardline} yards out, the model gives the offense a "
                    f"**{p_pass:.0%}** chance of passing, which at a cutoff of {THRESH:.0%} means a "
                    f"{'pass' if p_pass >= THRESH else 'run'}-oriented look.")
        if len(sim) >= 30:
            sentence += (f" In weeks 1–13, teams in a similar spot (same down, within 2 yards of the distance, "
                         f"within 10 yards of the field position; {len(sim):,} plays) passed **{sim.is_pass.mean():.0%}** of the time.")
        else:
            sentence += " There are too few similar plays in weeks 1–13 to quote a historical pass rate."
        st.markdown(sentence)
        st.caption("The model sees only the situation, not the personnel, formation or the opponent's tendencies.")

# Tab 2 (How good is this?)
with tab_good:
    t = load_test()
    st.subheader("Test weeks 12–13: model vs. the best simple rule")
    st.markdown(f"**Baseline rule:** pass if the down is ≥ {BASE['down']} and yards to go ≥ {BASE['ydstogo']}, otherwise run. "
                f"This is the best simple rule found on weeks 1–13, using the costs below.")
    st.markdown(f"**Cost assumption:** guessing *run* when it was a pass costs **{COST_FN:g}** units; "
                f"guessing *pass* when it was a run costs **{COST_FP:g}** unit. "
                f"That implies a cutoff of {THRESH:.0%}.")
    thr = st.slider("Cutoff: call a pass look when P(pass) is at least…", 0.10, 0.90, float(THRESH), 0.01)

    def score_pred(y, pred):
        fn = int(((pred == 0) & (y == 1)).sum())
        fp = int(((pred == 1) & (y == 0)).sum())
        tn = int(((pred == 0) & (y == 0)).sum())
        tp = int(((pred == 1) & (y == 1)).sum())
        cost100 = 100 * (COST_FN * fn + COST_FP * fp) / len(y)
        return tp, fp, fn, tn, cost100

    y = t.is_pass.values
    mp = (t.prob_gb.values >= thr).astype(int)
    bp = t.baseline_pred.values
    tp, fp, fn, tn, mc = score_pred(y, mp)
    btp, bfp, bfn, btn, bc = score_pred(y, bp)

    a, b, c = st.columns(3)
    a.metric("Model cost / 100 plays", f"{mc:.1f}")
    b.metric("Baseline cost / 100 plays", f"{bc:.1f}")
    c.metric("Model saves", f"{bc - mc:.1f}", help="Lower cost is better. Positive means the model beats the baseline.")
    st.write(f"Over a typical game (~{PLAYS_PER_DEFENSE_GAME} snaps for one defense), that is about "
             f"**{(bc - mc) * PLAYS_PER_DEFENSE_GAME / 100:.1f} cost units** saved. "
             f"Model accuracy {100 * (tp + tn) / len(y):.1f}% vs. baseline {100 * (btp + btn) / len(y):.1f}% "
             f"(always guessing pass: {100 * y.mean():.1f}%).")

    st.markdown("**Confusion matrix at this cutoff (3,481 test plays)**")
    cm = pd.DataFrame({"Actually a pass": [tp, fn], "Actually a run": [fp, tn]},
                      index=["Called a pass look", "Called a run look"])
    st.dataframe(cm)
    st.caption(f"Mistakes cost: {fn:,} missed passes × {COST_FN:g} + {fp:,} false pass alarms × {COST_FP:g} "
               f"= {COST_FN * fn + COST_FP * fp:,.0f} units over {len(y):,} plays.")

    grid = np.arange(0.10, 0.91, 0.01)
    costs = [score_pred(y, (t.prob_gb.values >= g).astype(int))[4] for g in grid]
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(grid, costs, label="Model")
    ax.axhline(bc, color="gray", linestyle="--", label="Baseline rule")
    ax.axvline(thr, color="red", linestyle=":", label="Your cutoff")
    ax.set_xlabel("Cutoff"); ax.set_ylabel("Cost per 100 plays"); ax.legend()
    st.pyplot(fig)
    st.caption("Lower is better. Moving the cutoff trades missed passes against false pass alarms.")

    with st.expander("Other scores (from the notebook)"):
        m = pd.DataFrame(B["metrics"]).T[["accuracy", "AUC", "log_loss", "cost_per_100_plays"]]
        st.dataframe(m.round(3).astype(object).where(m.notna(), "—").astype(str))

# Tab 3 (When not to trust it)
with tab_limits:
    st.subheader("When not to trust it")
    seg = pd.DataFrame(B["segments"]).sort_values("accuracy")
    worst = seg.iloc[0]
    st.markdown(f"**Weakest segment:** *1st Down* — accuracy {worst['accuracy']:.0%} "
                f"({int(worst['plays']):,} test plays), costing {worst['cost_per_100']:.0f} units per 100 plays. "
                f"On 1st down the offense has more freedom to do anything, so the situation says little.")
    st.dataframe(seg.rename(columns={"segment": "Segment", "plays": "Plays", "accuracy": "Accuracy",
                                     "pass_rate": "Pass rate", "cost_per_100": "Cost / 100"}).round(3), hide_index=True)
    n = len(load_test()); p = float(((load_test().prob_gb >= THRESH).astype(int) == load_test().is_pass).mean())
    moe = 1.96 * np.sqrt(p * (1 - p) / n)
    st.markdown(f"**Small test sample:** only 2 weeks ({n:,} plays). Accuracy of {p:.1%} is uncertain by about "
                f"±{moe * 100:.1f} points, so treat small differences between models as noise.")
    st.markdown("**Range the model was trained on (weeks 1–9, 2026):**")
    rng = pd.DataFrame([{"Input": k, "Min": v[0], "Max": v[1]} for k, v in R.items()])
    st.dataframe(rng, hide_index=True)
    st.markdown("**Do not use it for:** predicting a specific team's tendencies, scouting an opponent's scheme, "
                "or any league/season other than the 2026 NFL regular season. It does not know the personnel, "
                "formation or injuries, and it was trained on only six weeks of games.")
    st.caption("Data: real 2026 NFL play-by-play, weeks 1–13 (nflverse / nflfastR format).")