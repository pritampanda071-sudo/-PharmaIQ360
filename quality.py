SPECIFICATIONS = {
    "Assay (%)": (95, 105),
    "Dissolution (%)": (80, None),
    "Friability (%)": (0, 1),
    "Hardness (kgf)": (4, 8),
    "Disintegration (min)": (0, 15),
    "Total Impurities (%)": (0, 0.5)
}

def evaluate_result(test_name, value):
    lower, upper = SPECIFICATIONS[test_name]

    if lower is not None and value < lower:
        return "OOS"

    if upper is not None and value > upper:
        return "OOS"

    return "PASS"