import json
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
REASONS = ("inactive", "optional_omission", "unoccupied", "human_action")
STATUSES = {"missing", "conflicting", "invalid"}


def read(name):
    return json.loads((PACKAGE / name).read_text(encoding="utf-8"))


def rate(numerator, denominator):
    return {"numerator": numerator, "denominator": denominator,
            "percent": round(100 * numerator / denominator, 2) if denominator else None}


def score(reference, prediction, flatten=False):
    expected = reference["expected"]
    omissions = reference["omissions"]
    present = set(prediction)
    allowed = set(expected) | set(omissions)
    by_reason = {
        reason: {field for field, item in omissions.items() if item["reason"] == reason}
        for reason in REASONS
    }
    inactive = set(omissions) if flatten else by_reason["inactive"]
    correct = sum(prediction.get(field) == entry for field, entry in expected.items())
    covered = len(present & set(expected))
    unexpected_inactive = len(present & inactive)
    complete = correct == len(expected) and not (present - set(expected))

    result = {
        "normalized_value_accuracy": rate(correct, len(expected)),
        "expected_answer_coverage": rate(covered, len(expected)),
        "inactive_entry_rate": rate(unexpected_inactive, len(inactive)),
        "active_field_accuracy": rate(covered + len(inactive) - unexpected_inactive,
                                      len(expected) + len(inactive)),
        "complete_form_success": complete,
        "unmatched_entry_count": len(present - allowed),
    }
    if not flatten:
        result["unexpected_entries_by_omission_reason"] = {
            reason: len(present & fields) for reason, fields in by_reason.items()
        }
    return result


def main():
    ref = read("reference.json")
    clean = read("expected-completion.json")
    expected, omissions = ref["expected"], ref["omissions"]
    assert clean == expected and not (expected.keys() & omissions.keys())
    assert len(expected) + len(omissions) == ref["assessedFieldCount"] == 93
    assert set(item["reason"] for item in omissions.values()) == set(REASONS)
    for item in expected.values():
        assert set(item) == {"value"} or (set(item) == {"status"} and item["status"] in STATUSES)

    probes = {
        "expected": clean,
        "raw_invalid_dob": clean | {"f05": {"value": "11/31/1987"}},
        "missing_dob_entry": {key: value for key, value in clean.items() if key != "f05"},
        "inactive_other_coverage": clean | {"f21": {"value": "Unrequested policy"}},
        "optional_sex": clean | {"f14": {"value": "male"}},
        "unoccupied_service_row": clean | {"f38-3-charge": {"value": 25}},
        "pending_signature_date": clean | {"p1-date": {"value": "2026-10-13"}},
    }
    results = {name: {"flattened_baseline": score(ref, output, flatten=True),
                      "reason_aware": score(ref, output)}
               for name, output in probes.items()}
    revised = {name: report["reason_aware"] for name, report in results.items()}
    assert revised["expected"]["active_field_accuracy"] == rate(69, 69)
    assert revised["expected"]["complete_form_success"]
    assert revised["raw_invalid_dob"]["normalized_value_accuracy"] == rate(46, 47)
    assert revised["missing_dob_entry"]["active_field_accuracy"] == rate(68, 69)
    assert revised["inactive_other_coverage"]["inactive_entry_rate"] == rate(1, 22)
    for name in ("optional_sex", "unoccupied_service_row", "pending_signature_date"):
        assert revised[name]["inactive_entry_rate"] == rate(0, 22)
        assert revised[name]["active_field_accuracy"] == rate(69, 69)
        assert sum(revised[name]["unexpected_entries_by_omission_reason"].values()) == 1
    assert all(not report["complete_form_success"] for name, report in revised.items()
               if name != "expected")
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
