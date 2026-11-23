"""Keep LO6.2 guidance aligned with the source training catalog."""

import ast
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


def test_secure_development_guide_matches_training_catalog():
    source = (
        ROOT / "governance-api/app/citizen_guidance.py"
    ).read_text()

    guide = (
        ROOT
        / "compliance/guidance"
        / "lo6-2-citizen-developer-secure-practices.md"
    ).read_text()

    tree = ast.parse(source)

    nodes = [
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name)
            and target.id == "TRAINING_CATALOG"
            for target in node.targets
        )
    ]

    assert len(nodes) == 1
    catalog = ast.literal_eval(nodes[0])

    assert len(catalog) >= 7

    for control_id, module in catalog.items():
        assert control_id in guide
        assert module["module_id"] in guide
        assert module["title"] in guide

        for guidance in module["guidance"]:
            expected = (
                guidance.strip()
                .replace("|", r"\\|")
                .replace("\\n", " ")
            )
            assert expected in guide

    assert "self-attested" in guide
    assert "does not itself technically enforce" in guide


def test_lo6_2_requirement_exists():
    matrix = (
        ROOT
        / "compliance/learning-objective-assurance-matrix.md"
    ).read_text()

    assert "| LO6.2 |" in matrix
