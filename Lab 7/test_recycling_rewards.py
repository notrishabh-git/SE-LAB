"""Property based robustness checks for the recycling reward functions."""

from hypothesis import given, strategies as st

from recycling_rewards import parse_collection, weight_average, net_points


@given(st.text() | st.none())
def test_parse_collection_no_crash(value):
    result = parse_collection(value)
    assert result is None or (
        isinstance(result, tuple)
        and len(result) == 2
        and isinstance(result[0], str)
        and result[0]
        and isinstance(result[1], float)
        and result[1] >= 0
    )


@given(st.text() | st.none())
def test_weight_average_no_crash(value):
    result = weight_average(value)
    assert result is None or (isinstance(result, int) and result >= 0)


@given(st.text() | st.none())
def test_net_points_no_crash(value):
    result = net_points(value)
    assert result is None or (isinstance(result, float) and result >= 0)


def test_valid_examples():
    assert parse_collection(" paper:12 ") == ("Paper", 12.0)
    assert weight_average("5,12,20") == 12
    assert net_points("80|10") == 150.0


@given(st.text())
def test_parse_collection_rejects_non_finite_or_negative_weights(material):
    assert parse_collection(f"{material}:nan") is None
    assert parse_collection(f"{material}:-1") is None

