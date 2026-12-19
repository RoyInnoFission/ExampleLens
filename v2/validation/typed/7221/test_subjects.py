#  This file was automatically generated using Pynguin.

import sys
import subjects

subjects_ = sys.modules["subjects"]


def test_0():
    var_0 = ""
    assert var_0 == ""
    var_1 = "^>$LE.k[RN-e?"
    assert var_1 == "^>$LE.k[RN-e?"
    var_2 = subjects_.UQRatio(a=var_0, b=var_1)
    assert var_2 == 0
    var_3 = subjects_.partial_token_set_ratio(a=var_0, b=var_0)
    assert var_3 == 0
    var_4 = -2032
    assert var_4 == -2032
    var_5 = subjects_.index_realsorted(a=var_3, b=var_2, c=var_4)
    assert var_5 == "[2, 0, 1]"
    var_6 = "g>[./*/bMf[35w0"
    assert var_6 == "g>[./*/bMf[35w0"
    var_7 = subjects_.partial_token_sort_ratio(a=var_6, b=var_6)
    assert var_7 == 100
    var_8 = subjects_.UWRatio(a=var_5, b=var_5)
    assert var_8 == 100
    var_9 = "_8 gyvY8}hIg>Dup~[9"
    assert var_9 == "_8 gyvY8}hIg>Dup~[9"
    var_10 = subjects_.token_sort_ratio(a=var_6, b=var_9)
    assert var_10 == 21
    var_11 = "`%/fR)N-"
    assert var_11 == "`%/fR)N-"
    var_12 = subjects_.WRatio(a=var_9, b=var_11)
    assert var_12 == 22
    var_13 = subjects_.token_set_ratio(a=var_9, b=var_6)
    assert var_13 == 21
    var_14 = 145
    assert var_14 == 145
    var_15 = 2
    assert var_15 == 2
    var_16 = subjects_.circular_shifts(a=var_14, b=var_15, c=var_15)
    assert var_16 == "[(145, 2, 2), (2, 2, 145), (2, 145, 2)]"
    var_17 = subjects_.realsorted(a=var_15, b=var_14, c=var_8)
    assert var_17 == "[2, 100, 145]"
    var_18 = 3749
    assert var_18 == 3749
    var_19 = subjects_.is_sorted(a=var_18, b=var_12, c=var_13)
    assert var_19 is False
    var_20 = -782
    assert var_20 == -782
    var_21 = 641
    assert var_21 == 641
    var_22 = subjects_.index_natsorted(a=var_20, b=var_13, c=var_21)
    assert var_22 == "[0, 1, 2]"


def test_1():
    var_0 = "u]<0/OXAST["
    assert var_0 == "u]<0/OXAST["
    var_1 = subjects_.UWRatio(a=var_0, b=var_0)
    assert var_1 == 100
    var_2 = -577
    assert var_2 == -577
    var_3 = subjects_.is_sorted(a=var_1, b=var_1, c=var_2)
    assert var_3 is False
    var_4 = "\x0bj"
    assert var_4 == "\x0bj"
    var_5 = subjects_.WRatio(a=var_4, b=var_0)
    assert var_5 == 0
    var_6 = 2047
    assert var_6 == 2047
    var_7 = subjects_.humansorted(a=var_3, b=var_6, c=var_6)
    assert var_7 == "[False, 2047, 2047]"
    var_8 = -544
    assert var_8 == -544
    var_9 = 1333
    assert var_9 == 1333
    var_10 = subjects_.circular_shifts(a=var_8, b=var_9, c=var_9)
    assert var_10 == "[(-544, 1333, 1333), (1333, 1333, -544), (1333, -544, 1333)]"
    var_11 = ""
    assert var_11 == ""
    var_12 = subjects_.UWRatio(a=var_11, b=var_0)
    assert var_12 == 0
    var_13 = "1729nQ\n\tQ"
    assert var_13 == "1729nQ\n\tQ"
    var_14 = subjects_.QRatio(a=var_7, b=var_13)
    assert var_14 == 15
    var_15 = 3546
    assert var_15 == 3546
    var_16 = subjects_.natsorted(a=var_15, b=var_9, c=var_5)
    assert var_16 == "[0, 1333, 3546]"
    var_17 = 0
    assert var_17 == 0
    var_18 = subjects_.circular_shifts(a=var_12, b=var_6, c=var_17)
    assert var_18 == "[(0, 2047, 0), (2047, 0, 0), (0, 0, 2047)]"
    var_19 = "qn]^=<NH2:"
    assert var_19 == "qn]^=<NH2:"
    var_20 = subjects_.partial_token_sort_ratio(a=var_10, b=var_19)
    assert var_20 == 17


def test_2():
    var_0 = "50)Ab E^+!Yp@!!*#-<"
    assert var_0 == "50)Ab E^+!Yp@!!*#-<"
    var_1 = subjects_.QRatio(a=var_0, b=var_0)
    assert var_1 == 100
    var_2 = subjects_.token_set_ratio(a=var_0, b=var_0)
    assert var_2 == 100
    var_3 = 0
    assert var_3 == 0
    var_4 = 2058
    assert var_4 == 2058
    var_5 = subjects_.index_natsorted(a=var_1, b=var_3, c=var_4)
    assert var_5 == "[1, 0, 2]"
    var_6 = '(=Y." ;DVyu~k*Dp5Lx'
    assert var_6 == '(=Y." ;DVyu~k*Dp5Lx'
    var_7 = subjects_.UWRatio(a=var_6, b=var_5)
    assert var_7 == 51
    var_8 = subjects_.partial_token_set_ratio(a=var_6, b=var_5)
    assert var_8 == 40
    var_9 = "'y{aR=Pq78!Qs\n"
    assert var_9 == "'y{aR=Pq78!Qs\n"
    var_10 = "[n\n4 "
    assert var_10 == "[n\n4 "
    var_11 = subjects_.QRatio(a=var_9, b=var_10)
    assert var_11 == 13
    var_12 = "8,y4NiW="
    assert var_12 == "8,y4NiW="
    var_13 = subjects_.QRatio(a=var_12, b=var_9)
    assert var_13 == 21
    var_14 = subjects_.spy(a=var_4, b=var_2, c=var_1)
    assert var_14 == "[2058]"


def test_3():
    var_0 = 2
    assert var_0 == 2
    var_1 = -1
    assert var_1 == -1
    var_2 = subjects_.index_humansorted(a=var_0, b=var_0, c=var_1)
    assert var_2 == "[2, 0, 1]"
    var_3 = "b8"
    assert var_3 == "b8"
    var_4 = subjects_.partial_token_set_ratio(a=var_3, b=var_2)
    assert var_4 == 0
    var_5 = -5774
    assert var_5 == -5774
    var_6 = 2467
    assert var_6 == 2467
    var_7 = 1
    assert var_7 == 1
    var_8 = subjects_.index_natsorted(a=var_5, b=var_6, c=var_7)
    assert var_8 == "[0, 2, 1]"
    var_9 = 2
    assert var_9 == 2
    var_10 = subjects_.windowed(a=var_4, b=var_9, c=var_6)
    assert var_10 == "[(0, 2), (2, 2467)]"
    var_11 = 'T"bg{\t)C\x0b*'
    assert var_11 == 'T"bg{\t)C\x0b*'
    var_12 = subjects_.WRatio(a=var_11, b=var_10)
    assert var_12 == 45
    var_13 = 616
    assert var_13 == 616
    var_14 = -3656
    assert var_14 == -3656
    var_15 = subjects_.windowed(a=var_9, b=var_13, c=var_14)
    assert var_15 == "[(2, 616), (616, -3656)]"
    var_16 = 0
    assert var_16 == 0
    var_17 = subjects_.intersperse(a=var_16, b=var_6, c=var_4)
    assert var_17 == "[0, 0, 2467, 0, 0]"


def test_4():
    var_0 = ",hnjBkUO5D]}bb'$%db"
    assert var_0 == ",hnjBkUO5D]}bb'$%db"
    var_1 = subjects_.UQRatio(a=var_0, b=var_0)
    assert var_1 == 100
    var_2 = "R@X&u"
    assert var_2 == "R@X&u"
    var_3 = subjects_.UWRatio(a=var_0, b=var_2)
    assert var_3 == 36
    var_4 = 1134
    assert var_4 == 1134
    var_5 = subjects_.substrings_indexes(a=var_1, b=var_4, c=var_4)
    assert (
        var_5
        == "[([100], 0, 1), ([1134], 1, 2), ([1134], 2, 3), ([100, 1134], 0, 2), ([1134, 1134], 1, 3), ([100, 1134, 1134], 0, 3)]"
    )
    var_6 = 1756
    assert var_6 == 1756
    var_7 = subjects_.is_sorted(a=var_1, b=var_3, c=var_6)
    assert var_7 is False
    var_8 = "N?h*Kg"
    assert var_8 == "N?h*Kg"
    var_9 = "l~d;vLF%?x;M6"
    assert var_9 == "l~d;vLF%?x;M6"
    var_10 = subjects_.partial_token_sort_ratio(a=var_8, b=var_9)
    assert var_10 == 33
    var_11 = 2195
    assert var_11 == 2195
    var_12 = subjects_.spy(a=var_11, b=var_11, c=var_7)
    assert var_12 == "[2195]"
    var_13 = 2666
    assert var_13 == 2666
    var_14 = 0
    assert var_14 == 0
    var_15 = 2
    assert var_15 == 2
    var_16 = subjects_.humansorted(a=var_13, b=var_14, c=var_15)
    assert var_16 == "[0, 2, 2666]"
    var_17 = -2511
    assert var_17 == -2511
    var_18 = subjects_.natsorted(a=var_17, b=var_14, c=var_3)
    assert var_18 == "[-2511, 0, 36]"
    var_19 = 1031
    assert var_19 == 1031
    var_20 = -3458
    assert var_20 == -3458
    var_21 = subjects_.realsorted(a=var_10, b=var_19, c=var_20)
    assert var_21 == "[-3458, 33, 1031]"
