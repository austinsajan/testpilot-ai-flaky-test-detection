import pytest

from app.detection.reliability import reliability_band, reliability_score


def test_all_pass_is_100_percent(make_history):
    assert reliability_score(make_history("PPPPP")) == 100.0


def test_all_fail_is_0_percent(make_history):
    assert reliability_score(make_history("FFFF")) == 0.0


@pytest.mark.parametrize(
    "pattern, expected",
    [("PPPPPPPFFF", 70.0), ("PF", 50.0), ("PPF", 66.67), ("PPPPPPPPPF", 90.0)],
)
def test_mixed_reliability(make_history, pattern, expected):
    # Reliability = successful / total * 100, rounded to 2 decimals
    assert reliability_score(make_history(pattern)) == expected


def test_empty_history_returns_none():
    assert reliability_score([]) is None
    assert reliability_band(None) == "N/A"


@pytest.mark.parametrize("bad", [None, "PPF", [True, False]])
def test_invalid_input_rejected(bad):
    with pytest.raises(TypeError):
        reliability_score(bad)


@pytest.mark.parametrize(
    "score, band",
    [(100, "Reliable"), (90, "Mostly reliable"), (60, "Unreliable"), (10, "Highly unreliable")],
)
def test_bands(score, band):
    assert reliability_band(score) == band


@pytest.mark.parametrize("bad", [-1, 101])
def test_band_rejects_out_of_range(bad):
    with pytest.raises(ValueError):
        reliability_band(bad)
