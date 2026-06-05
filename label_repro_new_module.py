"""Brand-new module path for label-repro (new-file labeling)."""

NEW_MODULE_MARKER = "label-repro-new-module"


def describe_repro_case():
    return {
        "case": "new-file",
        "purpose": "exercise path-based labeling on review.cursor.com",
        "marker": NEW_MODULE_MARKER,
    }
