"""Macro generator for the manuscript: TeX-safe names, deterministic output."""

from __future__ import annotations

from scripts.build_paper_numbers import CONDITIONS, _fmt, _macro, per_condition, render


def test_macro_names_are_letters_only() -> None:
    assert _macro("StatusC4Int") == "StatusCFourInt"
    assert _macro("IntR2Auroc") == "IntRTwoAuroc"
    assert _macro("CThreeDelta05") == "CThreeDeltaZeroFive"


def test_render_is_sorted_and_uses_num_prefix() -> None:
    text = render({"B1": "0.5", "A": "x"})
    lines = text.splitlines()
    assert lines[1] == "\\newcommand{\\numA}{x}"
    assert lines[2] == "\\newcommand{\\numBOne}{0.5}"


def test_fmt_rounds_floats_and_keeps_ints_and_text() -> None:
    assert _fmt(0.12345, 3) == "0.123"
    assert _fmt(7, 3) == "7"
    assert _fmt("refuted", 3) == "refuted"


def test_per_condition_reads_oracle_and_both_coverages() -> None:
    def cell(cov: float) -> dict[str, float]:
        return {"empirical_coverage": cov}

    d09 = {
        "conditions": {
            cond: {"M2": {"oracle_aurc": 0.1 + i / 100}}
            for i, cond in enumerate(CONDITIONS.values())
        },
        "conformal": {
            cond: {
                "carried_over": {"0.1": cell(0.5), "0.2": cell(0.4)},
                "refit": {"0.1": cell(0.9), "0.2": cell(0.8)},
            }
            for cond in CONDITIONS.values()
        },
    }
    out = per_condition("Int", d09)
    assert len(out) == 5 * len(CONDITIONS)
    assert out["IntOracleDropTonece"] == "0.120"
    assert out["IntCovAlphatenDropTonece"] == "0.500"
    assert out["IntRefitCovAlphatwentyFull"] == "0.800"
