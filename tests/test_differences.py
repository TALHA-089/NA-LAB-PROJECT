import numpy as np
from src.differences import difference_table


def test_cubic_has_constant_third_difference():
    x = np.arange(8)
    table = difference_table(x ** 3)
    assert len(table) == 8              # y, d1, ... d7
    assert np.allclose(table[3], 6)     # third differences of x^3 equal 3! = 6
    assert np.allclose(table[4], 0)     # fourth differences vanish

