#  This file was automatically generated using Pynguin.

import sys
import subjects

subjects_ = sys.modules["subjects"]


def test_0():
    var_0 = "BG,#CWq '/kGKa*T"
    assert var_0 == "BG,#CWq '/kGKa*T"
    var_1 = "\x0bBH`c]("
    assert var_1 == "\x0bBH`c]("
    var_2 = subjects_.token_sort_ratio(a=var_0, b=var_1)
    assert var_2 == 35
    var_3 = "+rH}/UGA3LE<YC!T"
    assert var_3 == "+rH}/UGA3LE<YC!T"
    var_4 = "5 H}@Z]"
    assert var_4 == "5 H}@Z]"
    var_5 = subjects_.token_sort_ratio(a=var_3, b=var_4)
    assert var_5 == 21
    var_6 = 2600
    assert var_6 == 2600
    var_7 = subjects_.circular_shifts(a=var_5, b=var_6, c=var_2)
    assert var_7 == "[(21, 2600, 35), (2600, 35, 21), (35, 21, 2600)]"
    var_8 = -496
    assert var_8 == -496
    var_9 = 3
    assert var_9 == 3
    var_10 = subjects_.humansorted(a=var_8, b=var_2, c=var_9)
    assert var_10 == "[-496, 3, 35]"
    var_11 = -848
    assert var_11 == -848
    var_12 = 2813
    assert var_12 == 2813
    var_13 = 3263
    assert var_13 == 3263
    var_14 = subjects_.is_sorted(a=var_11, b=var_12, c=var_13)
    assert var_14 is True
    var_15 = subjects_.UWRatio(a=var_1, b=var_1)
    assert var_15 == 100
    var_16 = -1
    assert var_16 == -1
    var_17 = 2
    assert var_17 == 2
    var_18 = subjects_.intersperse(a=var_16, b=var_8, c=var_17)
    assert var_18 == "[-1, 0, -496, 0, 2]"
    var_19 = -2379
    assert var_19 == -2379
    var_20 = -3378
    assert var_20 == -3378
    var_21 = subjects_.windowed(a=var_19, b=var_20, c=var_9)
    assert var_21 == "[(-2379, -3378), (-3378, 3)]"
    var_22 = "o?(rin*j\\TEkMD G\x0c"
    assert var_22 == "o?(rin*j\\TEkMD G\x0c"
    var_23 = subjects_.token_sort_ratio(a=var_3, b=var_22)
    assert var_23 == 28
    var_24 = "t7R{{1oHZ1~=':"
    assert var_24 == "t7R{{1oHZ1~=':"
    var_25 = "<\tC=Tev8|L1AvyOyLA"
    assert var_25 == "<\tC=Tev8|L1AvyOyLA"
    var_26 = subjects_.QRatio(a=var_24, b=var_25)
    assert var_26 == 31
    var_27 = 0
    assert var_27 == 0
    var_28 = -396
    assert var_28 == -396
    var_29 = subjects_.realsorted(a=var_27, b=var_11, c=var_28)
    assert var_29 == "[-848, -396, 0]"


def test_1():
    var_0 = "0|"
    assert var_0 == "0|"
    var_1 = "IbSpSVC4=tT\",'qhiI"
    assert var_1 == "IbSpSVC4=tT\",'qhiI"
    var_2 = subjects_.partial_token_sort_ratio(a=var_0, b=var_1)
    assert var_2 == 0


def test_2():
    var_0 = 'F\x0b"Lz98W7;t0M)'
    assert var_0 == 'F\x0b"Lz98W7;t0M)'
    var_1 = subjects_.partial_token_set_ratio(a=var_0, b=var_0)
    assert var_1 == 100
    var_2 = "5"
    assert var_2 == "5"
    var_3 = "t&4m)"
    assert var_3 == "t&4m)"
    var_4 = subjects_.token_set_ratio(a=var_2, b=var_3)
    assert var_4 == 0
    var_5 = -623
    assert var_5 == -623
    var_6 = 0
    assert var_6 == 0
    var_7 = subjects_.index_natsorted(a=var_5, b=var_4, c=var_6)
    assert var_7 == "[0, 1, 2]"
    var_8 = subjects_.realsorted(a=var_1, b=var_4, c=var_1)
    assert var_8 == "[0, 100, 100]"
    var_9 = "4z\\mwiZ\t"
    assert var_9 == "4z\\mwiZ\t"
    var_10 = "vb)&|oR.b\r"
    assert var_10 == "vb)&|oR.b\r"
    var_11 = subjects_.WRatio(a=var_9, b=var_10)
    assert var_11 == 13
    var_12 = 2
    assert var_12 == 2
    var_13 = subjects_.spy(a=var_6, b=var_12, c=var_5)
    assert var_13 == "[0]"


def test_3():
    var_0 = -3258
    assert var_0 == -3258
    var_1 = 1243
    assert var_1 == 1243
    var_2 = 2946
    assert var_2 == 2946
    var_3 = subjects_.substrings_indexes(a=var_0, b=var_1, c=var_2)
    assert (
        var_3
        == "[([-3258], 0, 1), ([1243], 1, 2), ([2946], 2, 3), ([-3258, 1243], 0, 2), ([1243, 2946], 1, 3), ([-3258, 1243, 2946], 0, 3)]"
    )
    var_4 = 148
    assert var_4 == 148
    var_5 = 1
    assert var_5 == 1
    var_6 = subjects_.index_natsorted(a=var_4, b=var_4, c=var_5)
    assert var_6 == "[2, 0, 1]"
    var_7 = -1
    assert var_7 == -1
    var_8 = -88
    assert var_8 == -88
    var_9 = subjects_.index_realsorted(a=var_7, b=var_7, c=var_8)
    assert var_9 == "[2, 0, 1]"
    var_10 = 0
    assert var_10 == 0
    var_11 = subjects_.substrings_indexes(a=var_0, b=var_1, c=var_10)
    assert (
        var_11
        == "[([-3258], 0, 1), ([1243], 1, 2), ([0], 2, 3), ([-3258, 1243], 0, 2), ([1243, 0], 1, 3), ([-3258, 1243, 0], 0, 3)]"
    )
    var_12 = subjects_.UQRatio(a=var_9, b=var_3)
    assert var_12 == 11
    var_13 = 0
    assert var_13 == 0
    var_14 = -1
    assert var_14 == -1
    var_15 = 2
    assert var_15 == 2
    var_16 = subjects_.realsorted(a=var_13, b=var_14, c=var_15)
    assert var_16 == "[-1, 0, 2]"
    var_17 = "z"
    assert var_17 == "z"
    var_18 = subjects_.QRatio(a=var_9, b=var_17)
    assert var_18 == 0
    var_19 = -1401
    assert var_19 == -1401
    var_20 = 872
    assert var_20 == 872
    var_21 = subjects_.spy(a=var_19, b=var_14, c=var_20)
    assert var_21 == "[-1401]"
    var_22 = 2
    assert var_22 == 2
    var_23 = 3145
    assert var_23 == 3145
    var_24 = subjects_.circular_shifts(a=var_22, b=var_2, c=var_23)
    assert var_24 == "[(2, 2946, 3145), (2946, 3145, 2), (3145, 2, 2946)]"
    var_25 = "%Pz4\n@fn[XBD"
    assert var_25 == "%Pz4\n@fn[XBD"
    var_26 = subjects_.WRatio(a=var_9, b=var_25)
    assert var_26 == 39


def test_4():
    var_0 = 2691
    assert var_0 == 2691
    var_1 = -1167
    assert var_1 == -1167
    var_2 = 509
    assert var_2 == 509
    var_3 = subjects_.humansorted(a=var_0, b=var_1, c=var_2)
    assert var_3 == "[-1167, 509, 2691]"
    var_4 = "!!::@Y"
    assert var_4 == "!!::@Y"
    var_5 = "6j+j/)0eb,\\?74dmyY"
    assert var_5 == "6j+j/)0eb,\\?74dmyY"
    var_6 = subjects_.UWRatio(a=var_4, b=var_5)
    assert var_6 == 60
    var_7 = -1421
    assert var_7 == -1421
    var_8 = 0
    assert var_8 == 0
    var_9 = subjects_.humansorted(a=var_7, b=var_0, c=var_8)
    assert var_9 == "[-1421, 0, 2691]"


def test_5():
    var_0 = -1935
    assert var_0 == -1935
    var_1 = -5541
    assert var_1 == -5541
    var_2 = 1702
    assert var_2 == 1702
    var_3 = subjects_.windowed(a=var_0, b=var_1, c=var_2)
    assert var_3 == "[(-1935, -5541), (-5541, 1702)]"
    var_4 = subjects_.partial_token_sort_ratio(a=var_3, b=var_3)
    assert var_4 == 100
    var_5 = "sDTf\n%|6]JW"
    assert var_5 == "sDTf\n%|6]JW"
    var_6 = subjects_.WRatio(a=var_5, b=var_5)
    assert var_6 == 100
    var_7 = 2664
    assert var_7 == 2664
    var_8 = 2386
    assert var_8 == 2386
    var_9 = subjects_.windowed(a=var_7, b=var_0, c=var_8)
    assert var_9 == "[(2664, -1935), (-1935, 2386)]"
    var_10 = "?D= gKXPhN{e!?U=,R2"
    assert var_10 == "?D= gKXPhN{e!?U=,R2"
    var_11 = "q>TiH)~e!S9B"
    assert var_11 == "q>TiH)~e!S9B"
    var_12 = subjects_.UWRatio(a=var_10, b=var_11)
    assert var_12 == 86
    var_13 = 2
    assert var_13 == 2
    var_14 = 3524
    assert var_14 == 3524
    var_15 = subjects_.circular_shifts(a=var_13, b=var_14, c=var_8)
    assert var_15 == "[(2, 3524, 2386), (3524, 2386, 2), (2386, 2, 3524)]"
    var_16 = 1
    assert var_16 == 1
    var_17 = subjects_.substrings_indexes(a=var_16, b=var_14, c=var_8)
    assert (
        var_17
        == "[([1], 0, 1), ([3524], 1, 2), ([2386], 2, 3), ([1, 3524], 0, 2), ([3524, 2386], 1, 3), ([1, 3524, 2386], 0, 3)]"
    )
    var_18 = 2
    assert var_18 == 2
    var_19 = subjects_.circular_shifts(a=var_13, b=var_12, c=var_18)
    assert var_19 == "[(2, 86, 2), (86, 2, 2), (2, 2, 86)]"
    var_20 = subjects_.windowed(a=var_7, b=var_8, c=var_2)
    assert var_20 == "[(2664, 2386), (2386, 1702)]"
    var_21 = 0
    assert var_21 == 0
    var_22 = -580
    assert var_22 == -580
    var_23 = subjects_.circular_shifts(a=var_12, b=var_21, c=var_22)
    assert var_23 == "[(86, 0, -580), (0, -580, 86), (-580, 86, 0)]"


def test_6():
    var_0 = -356
    assert var_0 == -356
    var_1 = 1645
    assert var_1 == 1645
    var_2 = subjects_.circular_shifts(a=var_0, b=var_1, c=var_0)
    assert var_2 == "[(-356, 1645, -356), (1645, -356, -356), (-356, -356, 1645)]"
    var_3 = 2
    assert var_3 == 2
    var_4 = 1558
    assert var_4 == 1558
    var_5 = subjects_.spy(a=var_3, b=var_3, c=var_4)
    assert var_5 == "[2]"
    var_6 = -181
    assert var_6 == -181
    var_7 = subjects_.windowed(a=var_1, b=var_4, c=var_6)
    assert var_7 == "[(1645, 1558), (1558, -181)]"
    var_8 = 1358
    assert var_8 == 1358
    var_9 = subjects_.index_natsorted(a=var_8, b=var_8, c=var_0)
    assert var_9 == "[2, 0, 1]"
    var_10 = 2411
    assert var_10 == 2411
    var_11 = subjects_.humansorted(a=var_8, b=var_10, c=var_8)
    assert var_11 == "[1358, 1358, 2411]"


def test_7():
    var_0 = "|wf^B!aca-iiO"
    assert var_0 == "|wf^B!aca-iiO"
    var_1 = "<3l]:= ;hoU]"
    assert var_1 == "<3l]:= ;hoU]"
    var_2 = subjects_.UWRatio(a=var_0, b=var_1)
    assert var_2 == 36
    var_3 = 'V0eZcUU"J'
    assert var_3 == 'V0eZcUU"J'
    var_4 = subjects_.WRatio(a=var_1, b=var_3)
    assert var_4 == 26
    var_5 = 1745
    assert var_5 == 1745
    var_6 = 0
    assert var_6 == 0
    var_7 = 1811
    assert var_7 == 1811
    var_8 = subjects_.natsorted(a=var_5, b=var_6, c=var_7)
    assert var_8 == "[0, 1745, 1811]"
    var_9 = -3245
    assert var_9 == -3245
    var_10 = -697
    assert var_10 == -697
    var_11 = 2
    assert var_11 == 2
    var_12 = subjects_.index_realsorted(a=var_9, b=var_10, c=var_11)
    assert var_12 == "[0, 1, 2]"
    var_13 = -1621
    assert var_13 == -1621
    var_14 = subjects_.index_realsorted(a=var_13, b=var_4, c=var_6)
    assert var_14 == "[0, 2, 1]"


def test_8():
    var_0 = 0
    assert var_0 == 0
    var_1 = -184
    assert var_1 == -184
    var_2 = subjects_.index_humansorted(a=var_0, b=var_0, c=var_1)
    assert var_2 == "[2, 0, 1]"
    var_3 = 736
    assert var_3 == 736
    var_4 = subjects_.realsorted(a=var_3, b=var_1, c=var_1)
    assert var_4 == "[-184, -184, 736]"
    var_5 = 2
    assert var_5 == 2
    var_6 = -486
    assert var_6 == -486
    var_7 = subjects_.index_realsorted(a=var_5, b=var_6, c=var_3)
    assert var_7 == "[1, 0, 2]"
    var_8 = 2303
    assert var_8 == 2303
    var_9 = subjects_.circular_shifts(a=var_6, b=var_6, c=var_8)
    assert var_9 == "[(-486, -486, 2303), (-486, 2303, -486), (2303, -486, -486)]"
    var_10 = "cS"
    assert var_10 == "cS"
    var_11 = "SPB\x0c^!H4xzc>~nLD"
    assert var_11 == "SPB\x0c^!H4xzc>~nLD"
    var_12 = subjects_.partial_token_sort_ratio(a=var_10, b=var_11)
    assert var_12 == 50
    var_13 = -3211
    assert var_13 == -3211
    var_14 = 2977
    assert var_14 == 2977
    var_15 = subjects_.spy(a=var_13, b=var_14, c=var_8)
    assert var_15 == "[-3211]"
    var_16 = "%)^Vu|XbVAoMiJ)c)"
    assert var_16 == "%)^Vu|XbVAoMiJ)c)"
    var_17 = subjects_.partial_token_set_ratio(a=var_10, b=var_16)
    assert var_17 == 50
    var_18 = ",:C=xtIg<eAF*8y"
    assert var_18 == ",:C=xtIg<eAF*8y"
    var_19 = ")6V.s%eeB-m%3"
    assert var_19 == ")6V.s%eeB-m%3"
    var_20 = subjects_.WRatio(a=var_18, b=var_19)
    assert var_20 == 32
