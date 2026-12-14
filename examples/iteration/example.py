"""Compare two activity thresholds on invented scores and labels."""

# Case name, motion score, expected activity.
CASES = (
    ("still", 0, False),
    ("brief_jostle", 3, False),
    ("slow_walk", 4, True),
    ("steady_walk", 5, True),
    ("run", 8, True),
)


def evaluate(threshold):
    return {
        name: (score >= threshold) == active
        for name, score, active in CASES
    }


def compare(control, candidate):
    regressions = [name for name in control if control[name] and not candidate[name]]
    improved = sum(candidate.values()) > sum(control.values())
    return regressions, "ACCEPT" if improved and not regressions else "REJECT"


def main():
    control = evaluate(6)
    candidate = evaluate(3)
    regressions, decision = compare(control, candidate)
    print(f"Control: {sum(control.values())}/{len(CASES)} correct")
    print(f"Candidate: {sum(candidate.values())}/{len(CASES)} correct")
    for name in regressions:
        print(f"Regression: {name} (PASS -> FAIL)")
    print(decision)


if __name__ == "__main__":
    main()
