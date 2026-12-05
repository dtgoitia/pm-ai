"""check_implementations.py: implementation tickets under product/implementations/."""

from pathlib import Path

import pytest

SCRIPT = "check_implementations.py"
VALID = {
    "product_ticket": "F-0001",
    "status": "coding",
    "implementation_verification_failures": "0",
    "product_verification_failures": "2",
}


@pytest.fixture
def write_implementation(product: Path):
    """write_implementation(name, **fields): write product/implementations/<name> with the given frontmatter."""

    def write(name: str, **fields: str) -> Path:
        (product / "implementations").mkdir(exist_ok=True)
        path = product / "implementations" / name
        lines = ["---", *(f"{k}: {v}" for k, v in fields.items()), "---", "", "## Proposed implementation", ""]
        path.write_text("\n".join(lines), encoding="utf-8")
        return path

    return write


@pytest.fixture
def feature(write_ticket):
    return write_ticket("F-0001-a.md", id="F-0001", title="a", type="feature", status="in_progress")


def problems(result) -> list[str]:
    return result.stderr.splitlines()


def test_valid_implementation_ticket_has_no_problems(feature, write_implementation, run):
    write_implementation("F-0001.md", **VALID)

    result = run(SCRIPT)

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["no implementation ticket problems found"]


def test_no_implementations_directory_is_fine(feature, run):
    assert run(SCRIPT).returncode == 0


@pytest.mark.parametrize("status", [
    "designing_implementation", "implementation_designed", "tasking_up", "tasked_up", "coding", "coded",
    "verifying_implementation", "implementation_verified", "verifying_product", "product_verified",
])
def test_every_status_of_the_loop_is_accepted(feature, write_implementation, run, status):
    write_implementation("F-0001.md", **{**VALID, "status": status})

    assert run(SCRIPT).returncode == 0


def test_product_ticket_not_matching_file_name(feature, write_ticket, write_implementation, run):
    write_ticket("F-0002-b.md", id="F-0002", title="b", type="feature", status="in_progress")
    path = write_implementation("F-0001.md", **{**VALID, "product_ticket": "F-0002"})

    result = run(SCRIPT)

    assert result.returncode == 1
    assert problems(result) == [f"name mismatch: F-0001.md implements F-0002, but should be named F-0002.md ({path})"]


def test_missing_product_ticket(feature, write_implementation, run):
    fields = {k: v for k, v in VALID.items() if k != "product_ticket"}
    path = write_implementation("F-0001.md", **fields)

    assert problems(run(SCRIPT)) == [f"missing product ticket: F-0001.md has no `product_ticket` field ({path})"]


def test_unknown_product_ticket(write_implementation, run):
    path = write_implementation("F-0009.md", **{**VALID, "product_ticket": "F-0009"})

    assert problems(run(SCRIPT)) == [f"unknown ID: F-0009.md implements F-0009, which doesn't exist ({path})"]


@pytest.mark.parametrize("status", ["implementing", "in_progress", "done", ""])
def test_invalid_status(feature, write_implementation, run, status):
    path = write_implementation("F-0001.md", **{**VALID, "status": status})

    shown = status or "(none)"
    expected = f"invalid status: F-0001.md has status {shown}, which isn't a status of the implementation loop ({path})"
    assert problems(run(SCRIPT)) == [expected]


@pytest.mark.parametrize("field", ["implementation_verification_failures", "product_verification_failures"])
@pytest.mark.parametrize("value", ["-1", "1.5", "two", ""])
def test_invalid_failure_count(feature, write_implementation, run, field, value):
    path = write_implementation("F-0001.md", **{**VALID, field: value})

    shown = value or "(none)"
    expected = f"invalid count: F-0001.md has {field} {shown}, which isn't a non-negative integer ({path})"
    assert problems(run(SCRIPT)) == [expected]


def test_missing_failure_count(feature, write_implementation, run):
    fields = {k: v for k, v in VALID.items() if k != "product_verification_failures"}
    path = write_implementation("F-0001.md", **fields)

    expected = (f"invalid count: F-0001.md has product_verification_failures (none), "
                f"which isn't a non-negative integer ({path})")
    assert problems(run(SCRIPT)) == [expected]


def test_problems_are_sorted_by_file(feature, write_ticket, write_implementation, run):
    write_ticket("F-0002-b.md", id="F-0002", title="b", type="feature", status="in_progress")
    second = write_implementation("F-0002.md", **{**VALID, "product_ticket": "F-0002", "status": "bogus"})
    first = write_implementation("F-0001.md", **{**VALID, "status": "bogus"})

    lines = problems(run(SCRIPT))

    assert [line.rsplit("(", 1)[1] for line in lines] == [f"{first})", f"{second})"]


def test_template_is_a_valid_implementation_ticket(feature, product, run):
    template = Path(__file__).resolve().parents[2] / "templates" / "implementation.md"
    (product / "implementations").mkdir()
    text = template.read_text(encoding="utf-8").replace("<PRODUCT_TICKET_ID>", "F-0001")
    (product / "implementations" / "F-0001.md").write_text(text, encoding="utf-8")

    result = run(SCRIPT)

    assert result.returncode == 0, result.stderr
    for section in ("## Proposed implementation", "## Tasks", "## Implementation verification notes",
                    "## Product verification notes"):
        assert section in text
