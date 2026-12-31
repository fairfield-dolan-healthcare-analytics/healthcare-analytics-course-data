# /// script
# requires-python = ">=3.11"
# dependencies = ["marimo>=0.25", "pandas>=2.2", "duckdb>=1.1"]
# ///
import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import duckdb
    return duckdb, mo, pd


@app.cell(hide_code=True)
def _(mo):
    mo.vstack([
        mo.Html('<div style="border-top:4px solid #c8102e;padding-top:12px"><b>Fairfield University · Dolan School of Business</b><br>DATA 6900 · Week 9 seminar companion · 15 minutes</div>'),
        mo.md("""
        # Would you sign this board slide?

        **“Our network exceeded the 15% readmission threshold.”**

        You chair the quality committee. The board asks whether **more than 15% of all
        eligible discharges** in Q1 had a readmission within 30 days. Above that threshold
        the board opens a review. The draft slide reports **20%** and recommends a review.
        Would you sign it?

        By the end you should be able to name the unit that gets one vote in a calculation,
        challenge an AI draft with a second assistant, and defend your own decision.

        **Case file** · Fictional network, Q1 2026, complete follow-up. One row per hospital.
        Each eligible discharge belongs to one hospital and counts at most once in the
        numerator. These are raw counts created for this exercise. The threshold is fictional.
        """)
    ])
    return


@app.cell
def _(mo, pd):
    case = pd.DataFrame({"hospital": ["Alder", "Birch"],
                         "eligible": [10, 90], "readmitted": [3, 9]})
    vote = mo.ui.radio(["Sign", "Revise", "Need more evidence"], label="First vote")
    prediction = mo.ui.text_area(label="Which rows or counts would you use? Why?", full_width=True)
    mo.vstack([mo.ui.table(case, selection=None), vote, prediction])
    return case, prediction, vote


@app.cell(hide_code=True)
def _(case, mo):
    packet = f"""Synthetic Q1 2026 network. Complete 30-day follow-up. One row per hospital.
Each eligible discharge counts once and has at most one counted readmission.
Did more than 15% of eligible discharges have a readmission? If so, open a review.
{case.to_csv(index=False)}
Draft Python: 100 * (case.readmitted / case.eligible).mean()
Slide: 20% of eligible discharges had a readmission. Open a review."""
    mo.md(f"""
    ## 1 · See whether an assistant catches it

    After voting, copy the case below into the AI built into molab (free, no API
    key) or any chat you already use. Use only these fictional numbers. The draft
    is a teaching example. Your assistant may object to it straight away, or it
    may go along with it. Save its actual answer either way.

    ```text
    {packet}
    ```

    > Explain the draft line by line. What gets equal weight? State the numerator
    > and denominator. Give me a one-sentence board recommendation and the
    > intermediate arithmetic so I can check it.

    ## 2 · Ask a second assistant to challenge it

    Open a different assistant if you have one. Otherwise start a fresh chat.
    Paste the same case, plus the proposed code and claim if they changed.
    Hold back the first chat's reasoning.

    > Review only. Try to disprove this recommendation. Compute the answer from
    > the original counts. Give a different question the draft could answer.
    > Show one change to hospital volume that would test your reasoning.
    > Separate an observed error from a possible limitation. Do not edit files.

    A fresh chat with the same assistant may repeat the same mistakes, and two
    assistants can agree and still be wrong. The check that counts is the one
    you do yourself in step 3.

    **Offline option** — one partner defends the draft while the other adds
    the two columns by hand. Swap roles and check each other's work.
    """)
    return (packet,)


@app.cell(hide_code=True)
def _(mo):
    draft = mo.ui.text_area(label="Record the author's claim and calculation", full_width=True)
    critique = mo.ui.text_area(label="What did the reviewer challenge? Record a claim you can check.", full_width=True)
    reveal = mo.ui.switch(label="I have made my prediction. Compare the two calculations.")
    mo.vstack([draft, critique, reveal])
    return critique, draft, reveal


@app.cell
def _(case, duckdb, mo, reveal):
    mo.stop(not reveal.value)
    by_hospital = 100 * (case.readmitted / case.eligible).mean()
    with duckdb.connect() as _db:
        _db.register("discharges", case)
        by_discharge = _db.execute("""
            SELECT 100.0 * SUM(readmitted) / SUM(eligible) FROM discharges
        """).fetchone()[0]
    mo.md(f"""
    ## 3 · Reproduce the finding

    | What gets one vote? | Hand calculation | Result |
    |---|---|---|
    | Each hospital | (30% + 10%) ÷ 2 | {by_hospital:.1f}% |
    | Each eligible discharge | (3 + 9) ÷ (10 + 90) | {by_discharge:.1f}% |

    The draft code correctly calculates the mean of the two hospital rates. The
    slide wrongly labels that mean as the share of eligible discharges with a
    readmission. The board asked about discharges. Birch accounts for 90 of 100 discharges, so its rate carries
    nine times Alder's weight. **12% falls below the trigger.** A reviewer who says
    “never average percentages” also needs correcting. Which question would make
    equal hospital weights appropriate?

    Try this revision with your assistant — *Use the discharge calculation, show the
    counts, and explain what we cannot infer about care quality.* Check every
    number in the revision yourself.
    """)
    return


@app.cell(hide_code=True)
def _(mo, reveal):
    mo.stop(not reveal.value)
    volume = mo.ui.slider(10, 90, step=10, value=10, show_value=True,
                          label="Alder eligible discharges")
    mo.vstack([mo.md("""
    **Try to break the conclusion.** Keep 100 discharges and the same two hospital
    rates. Predict what happens when Alder handles 30 discharges, then move the
    slider. Which result can cross the threshold without either hospital changing
    its rate?
    """), volume])
    return (volume,)


@app.cell(hide_code=True)
def _(mo, volume):
    _a = volume.value
    _events = 3 * (_a // 10) + (100 - _a) // 10
    mo.md(f"""Alder **{_a}** · Birch **{100 - _a}** · Mean hospital rate **20%**
    · Network **{_events}/100** · **{'Open review' if _events > 15 else 'Below trigger'}**

    A change in volume mix alone can move the network rate. These totals cannot
    tell us whether either hospital caused better outcomes. In Week 5 you saw
    published measures where raw counts may be unavailable. Never reconstruct a
    withheld count or pool risk-adjusted scores as if they were raw events.""")
    return


@app.cell(hide_code=True)
def _(mo):
    decision = mo.ui.text_area(label="Second vote — write your corrected slide, arithmetic and decision.", full_width=True)
    limits = mo.ui.text_area(label="What did you check yourself? What do you still trust? What won't you sign, and who decides?", full_width=True)
    mo.vstack([mo.md("""
    ## 4 · Make the call

    Return to the original 10 and 90 discharges. Answer without either chat open.
    For your Week 9 sign-off, identify a step in your own project where someone
    must choose the denominator. In Week 11, turn that choice into a question
    whose answer you can check independently. Download your notes before leaving.
    """), decision, limits])
    return decision, limits


@app.cell(hide_code=True)
def _(critique, decision, draft, limits, mo, packet, prediction, vote):
    _log = "\n\n".join([packet, f"First vote — {vote.value or 'undecided'}",
        prediction.value, "Author — " + draft.value, "Reviewer — " + critique.value,
        "My decision — " + decision.value, "Sign-off — " + limits.value])
    mo.download(_log.encode(), filename="week09-review.txt", label="Download my review log")
    return


if __name__ == "__main__":
    app.run()
