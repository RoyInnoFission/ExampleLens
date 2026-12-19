import subjects

def test_default_0():
    assert subjects.token_sort_ratio('aéb', 'ab') == 100

def test_default_1():
    assert subjects.token_sort_ratio('AB', 'ab') == 100

def test_default_2():
    assert subjects.partial_token_sort_ratio('aéb', 'ab') == 100

def test_default_3():
    assert subjects.partial_token_sort_ratio('AB', 'ab') == 100

def test_default_4():
    assert subjects.token_set_ratio('aéb', 'ab') == 100

def test_default_5():
    assert subjects.token_set_ratio('AB', 'ab') == 100

def test_default_6():
    assert subjects.partial_token_set_ratio('aéb', 'ab') == 100

def test_default_7():
    assert subjects.partial_token_set_ratio('AB', 'ab') == 100

def test_default_8():
    assert subjects.QRatio('aéb', 'ab') == 100

def test_default_9():
    assert subjects.QRatio('AB', 'ab') == 100

def test_default_10():
    assert subjects.WRatio('aéb', 'ab') == 100

def test_default_11():
    assert subjects.WRatio('AB', 'ab') == 100

def test_default_12():
    assert subjects.UQRatio('AB', 'ab') == 100

def test_default_13():
    assert subjects.UWRatio('AB', 'ab') == 100

def test_default_14():
    assert subjects.is_sorted(-3, 1, 1) == True

def test_default_15():
    assert subjects.is_sorted(1, 1, 1) == True

def test_default_16():
    assert subjects.intersperse(1, 1, 1) == '[1, 0, 1, 0, 1]'

def test_default_17():
    assert subjects.substrings_indexes(1, 1, 1) == '[([1], 0, 1), ([1], 1, 2), ([1], 2, 3), ([1, 1], 0, 2), ([1, 1], 1, 3), ([1, 1, 1], 0, 3)]'

def test_default_18():
    assert subjects.windowed(1, 1, 1) == '[(1, 1), (1, 1)]'

def test_default_19():
    assert subjects.spy(1, 1, 1) == '[1]'

def test_default_20():
    assert subjects.circular_shifts(3, 1, 1) == '[(3, 1, 1), (1, 1, 3), (1, 3, 1)]'

def test_default_21():
    assert subjects.natsorted(-3, 1, 1) == '[-3, 1, 1]'

def test_default_22():
    assert subjects.index_natsorted(-3, 1, 1) == '[0, 1, 2]'

def test_default_23():
    assert subjects.humansorted(-3, 1, 1) == '[-3, 1, 1]'

def test_default_24():
    assert subjects.index_humansorted(-3, 1, 1) == '[0, 1, 2]'

def test_default_25():
    assert subjects.realsorted(-3, 1, 1) == '[-3, 1, 1]'

def test_default_26():
    assert subjects.index_realsorted(-3, 1, 1) == '[0, 1, 2]'
