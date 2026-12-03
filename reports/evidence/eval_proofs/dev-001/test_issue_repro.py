from pkg.calc import sum_range

def test_sum_range_inclusive_bug():
    """Test that sum_range includes the stop value (should be inclusive)."""
    # According to the specification, summing from 1 to 5 inclusive should be 15.
    assert sum_range(1, 5) == 15
