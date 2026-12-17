# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-12-17
# ---
class ScientificPalette:
    STATUS = {
        "good": "#0ca30c",
        "warning": "#fab219",
        "serious": "#ec835a",
        "critical": "#d03b3b",
    }
    CATEGORICAL = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
    TEXT_MUTED = "#52514e"
    TEXT_PRIMARY = "#0b0b0b"
    GRID = "#dcdcd8"
    NEUTRAL = "#9a9a95"
    NEUTRAL_LIGHT = "#e8e8e4"
    SEVERITY = {"critical": "#b30000", "high": "#e34a33", "medium": "#fc8d59", "low": "#fdcc8a"}
    FOUND_BY = {"manual": "#2a78d6", "ai": "#eb6834", "to check": "#9a9a95"}
    PRE_STATUS = {"confirmed": "#a9b8c9", "unconfirmed": "#f0e1c0", "to check": "#e8e8e4"}
    RETEST = {"fixed": "#2a78d6", "partially fixed": "#eda100", "not fixed": "#d03b3b",
              "not yet re-tested": "#f4f4f1"}
