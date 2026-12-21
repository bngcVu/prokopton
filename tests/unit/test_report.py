from verifix.domain.models import Evidence, Finding, Verdict
from verifix.report.builder import ReportBuilder
from verifix.report.renderers import render_json, render_markdown

FINDING = Finding(
    rule_id="r1", category="sql_injection", message="m", path="src/routes/login.ts", line=6
)
TRUE_POSITIVE = Verdict(
    verdict="true_positive",
    confidence=0.9,
    reasoning="email đi thẳng vào câu truy vấn",
    evidence=[Evidence(path="src/routes/login.ts", line=6, content="x", role="sink")],
    fix="dùng truy vấn tham số hóa",
)
UNCERTAIN = Verdict(verdict="uncertain", confidence=0, reasoning="", uncertain_reason="hết bước")


def test_summary_counts_by_verdict() -> None:
    builder = ReportBuilder()
    builder.add(FINDING, TRUE_POSITIVE)
    builder.add(FINDING, UNCERTAIN)

    assert builder.summary() == {"true_positive": 1, "false_positive": 0, "uncertain": 1}


def test_json_round_trips_finding_and_verdict() -> None:
    builder = ReportBuilder()
    builder.add(FINDING, TRUE_POSITIVE)

    import json

    data = json.loads(render_json(builder))

    assert data["summary"]["true_positive"] == 1
    assert data["findings"][0]["finding"]["path"] == "src/routes/login.ts"
    assert data["findings"][0]["verdict"]["verdict"] == "true_positive"


def test_markdown_has_one_row_per_finding() -> None:
    builder = ReportBuilder()
    builder.add(FINDING, TRUE_POSITIVE)
    builder.add(FINDING, UNCERTAIN)

    markdown = render_markdown(builder)

    assert markdown.count("\n|") >= 2 + 2  # header + separator + 2 dòng finding
    assert "src/routes/login.ts:6" in markdown
    assert "dùng truy vấn tham số hóa" in markdown
    assert "hết bước" in markdown


def test_markdown_on_empty_report_has_no_rows() -> None:
    markdown = render_markdown(ReportBuilder())
    assert "0 finding" in markdown
