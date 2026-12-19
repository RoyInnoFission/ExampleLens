#  This file was automatically generated using Pynguin.

import sys
import subjects

subjects_ = sys.modules["subjects"]


def test_0():
    var_0 = "\nB0Wi4aWUysM&/B"
    assert var_0 == "\nB0Wi4aWUysM&/B"
    var_1 = subjects_.token_set_ratio(a=var_0, b=var_0)
    assert var_1 == 100
    var_2 = -3620
    assert var_2 == -3620
    var_3 = 1372
    assert var_3 == 1372
    var_4 = subjects_.natsorted(a=var_2, b=var_3, c=var_2)
    assert var_4 == "[-3620, -3620, 1372]"
    var_5 = '6L5TNH"l>U"$|'
    assert var_5 == '6L5TNH"l>U"$|'
    var_6 = "kwP9W+*Y871f%"
    assert var_6 == "kwP9W+*Y871f%"
    var_7 = subjects_.token_sort_ratio(a=var_5, b=var_6)
    assert var_7 == 10


def test_1():
    var_0 = "h*5[8z"
    assert var_0 == "h*5[8z"
    var_1 = subjects_.partial_token_set_ratio(a=var_0, b=var_0)
    assert var_1 == 100
    var_2 = subjects_.UWRatio(a=var_0, b=var_0)
    assert var_2 == 100
    var_3 = subjects_.UQRatio(a=var_0, b=var_0)
    assert var_3 == 100
    var_4 = 2717
    assert var_4 == 2717
    var_5 = subjects_.index_realsorted(a=var_2, b=var_3, c=var_4)
    assert var_5 == "[0, 1, 2]"
    var_6 = 2
    assert var_6 == 2
    var_7 = subjects_.intersperse(a=var_2, b=var_4, c=var_6)
    assert var_7 == "[100, 0, 2717, 0, 2]"
    var_8 = "J?WB8Z[jX7tc"
    assert var_8 == "J?WB8Z[jX7tc"
    var_9 = subjects_.partial_token_sort_ratio(a=var_8, b=var_0)
    assert var_9 == 50


def test_2():
    var_0 = 1918
    assert var_0 == 1918
    var_1 = -247
    assert var_1 == -247
    var_2 = subjects_.windowed(a=var_0, b=var_1, c=var_0)
    assert var_2 == "[(1918, -247), (-247, 1918)]"
    var_3 = 162
    assert var_3 == 162
    var_4 = subjects_.index_realsorted(a=var_3, b=var_1, c=var_3)
    assert var_4 == "[1, 0, 2]"
    var_5 = 2
    assert var_5 == 2
    var_6 = -1525
    assert var_6 == -1525
    var_7 = subjects_.index_realsorted(a=var_5, b=var_0, c=var_6)
    assert var_7 == "[2, 0, 1]"
    var_8 = 1122
    assert var_8 == 1122
    var_9 = subjects_.index_humansorted(a=var_8, b=var_0, c=var_3)
    assert var_9 == "[2, 0, 1]"
    var_10 = "\x0bkvj_,"
    assert var_10 == "\x0bkvj_,"
    var_11 = subjects_.token_sort_ratio(a=var_10, b=var_4)
    assert var_11 == 0
    var_12 = "RU$!EK$*g"
    assert var_12 == "RU$!EK$*g"
    var_13 = subjects_.partial_token_sort_ratio(a=var_12, b=var_9)
    assert var_13 == 40
    var_14 = " "
    assert var_14 == " "
    var_15 = "X=NV\t%"
    assert var_15 == "X=NV\t%"
    var_16 = subjects_.QRatio(a=var_14, b=var_15)
    assert var_16 == 0
    var_17 = 320
    assert var_17 == 320
    var_18 = subjects_.intersperse(a=var_1, b=var_3, c=var_17)
    assert var_18 == "[-247, 0, 162, 0, 320]"
    var_19 = 611
    assert var_19 == 611
    var_20 = -704
    assert var_20 == -704
    var_21 = subjects_.spy(a=var_6, b=var_19, c=var_20)
    assert var_21 == "[-1525]"
    var_22 = "CEC.qO#xbvt\t"
    assert var_22 == "CEC.qO#xbvt\t"
    var_23 = subjects_.QRatio(a=var_9, b=var_22)
    assert var_23 == 22
    var_24 = 2
    assert var_24 == 2
    var_25 = -876
    assert var_25 == -876
    var_26 = 0
    assert var_26 == 0
    var_27 = subjects_.intersperse(a=var_24, b=var_25, c=var_26)
    assert var_27 == "[2, 0, -876, 0, 0]"


def test_3():
    var_0 = "cJQ%GFyF$l*\x0cv0nOFF~"
    assert var_0 == "cJQ%GFyF$l*\x0cv0nOFF~"
    var_1 = "Fb\tZ\t;l>9"
    assert var_1 == "Fb\tZ\t;l>9"
    var_2 = subjects_.WRatio(a=var_0, b=var_1)
    assert var_2 == 86
    var_3 = subjects_.intersperse(a=var_2, b=var_2, c=var_2)
    assert var_3 == "[86, 0, 86, 0, 86]"
    var_4 = 2
    assert var_4 == 2
    var_5 = subjects_.index_humansorted(a=var_2, b=var_4, c=var_4)
    assert var_5 == "[1, 2, 0]"
    var_6 = subjects_.is_sorted(a=var_4, b=var_4, c=var_2)
    assert var_6 is True
    var_7 = -2115
    assert var_7 == -2115
    var_8 = -538
    assert var_8 == -538
    var_9 = subjects_.windowed(a=var_7, b=var_8, c=var_8)
    assert var_9 == "[(-2115, -538), (-538, -538)]"
    var_10 = 1
    assert var_10 == 1
    var_11 = subjects_.realsorted(a=var_7, b=var_4, c=var_10)
    assert var_11 == "[-2115, 1, 2]"
    var_12 = subjects_.realsorted(a=var_4, b=var_2, c=var_10)
    assert var_12 == "[1, 2, 86]"
    var_13 = 2139
    assert var_13 == 2139
    var_14 = -105
    assert var_14 == -105
    var_15 = subjects_.intersperse(a=var_13, b=var_14, c=var_7)
    assert var_15 == "[2139, 0, -105, 0, -2115]"
    var_16 = "} &T[>h5gHD,4GZ/+X`"
    assert var_16 == "} &T[>h5gHD,4GZ/+X`"
    var_17 = "sI&|^*h&abut`e %"
    assert var_17 == "sI&|^*h&abut`e %"
    var_18 = subjects_.partial_token_sort_ratio(a=var_16, b=var_17)
    assert var_18 == 24
    var_19 = -1950
    assert var_19 == -1950
    var_20 = -1419
    assert var_20 == -1419
    var_21 = subjects_.substrings_indexes(a=var_13, b=var_19, c=var_20)
    assert (
        var_21
        == "[([2139], 0, 1), ([-1950], 1, 2), ([-1419], 2, 3), ([2139, -1950], 0, 2), ([-1950, -1419], 1, 3), ([2139, -1950, -1419], 0, 3)]"
    )
    var_22 = 2168
    assert var_22 == 2168
    var_23 = subjects_.index_realsorted(a=var_10, b=var_13, c=var_22)
    assert var_23 == "[0, 1, 2]"


def test_4():
    var_0 = 851
    assert var_0 == 851
    var_1 = subjects_.is_sorted(a=var_0, b=var_0, c=var_0)
    assert var_1 is True


def test_5():
    var_0 = 175
    assert var_0 == 175
    var_1 = 2
    assert var_1 == 2
    var_2 = -722
    assert var_2 == -722
    var_3 = subjects_.realsorted(a=var_0, b=var_1, c=var_2)
    assert var_3 == "[-722, 2, 175]"
    var_4 = -665
    assert var_4 == -665
    var_5 = -465
    assert var_5 == -465
    var_6 = subjects_.realsorted(a=var_1, b=var_4, c=var_5)
    assert var_6 == "[-665, -465, 2]"
    var_7 = "hwR&h`"
    assert var_7 == "hwR&h`"
    var_8 = subjects_.token_set_ratio(a=var_7, b=var_6)
    assert var_8 == 14
    var_9 = 0
    assert var_9 == 0
    var_10 = 0
    assert var_10 == 0
    var_11 = subjects_.index_realsorted(a=var_9, b=var_9, c=var_10)
    assert var_11 == "[0, 1, 2]"
    var_12 = 532
    assert var_12 == 532
    var_13 = subjects_.circular_shifts(a=var_0, b=var_12, c=var_8)
    assert var_13 == "[(175, 532, 14), (532, 14, 175), (14, 175, 532)]"
    var_14 = 276
    assert var_14 == 276
    var_15 = subjects_.circular_shifts(a=var_2, b=var_1, c=var_14)
    assert var_15 == "[(-722, 2, 276), (2, 276, -722), (276, -722, 2)]"


def test_6():
    var_0 = 134
    assert var_0 == 134
    var_1 = 0
    assert var_1 == 0
    var_2 = 1467
    assert var_2 == 1467
    var_3 = subjects_.humansorted(a=var_0, b=var_1, c=var_2)
    assert var_3 == "[0, 134, 1467]"
    var_4 = 650
    assert var_4 == 650
    var_5 = 4581
    assert var_5 == 4581
    var_6 = 0
    assert var_6 == 0
    var_7 = subjects_.index_natsorted(a=var_4, b=var_5, c=var_6)
    assert var_7 == "[2, 0, 1]"
    var_8 = "rY'N"
    assert var_8 == "rY'N"
    var_9 = "v\x0b[:iE\\R"
    assert var_9 == "v\x0b[:iE\\R"
    var_10 = subjects_.WRatio(a=var_8, b=var_9)
    assert var_10 == 43
    var_11 = "_Iim\x0bMZ &>2(Ja;Je"
    assert var_11 == "_Iim\x0bMZ &>2(Ja;Je"
    var_12 = subjects_.partial_token_set_ratio(a=var_11, b=var_8)
    assert var_12 == 25
    var_13 = "g{Z*m"
    assert var_13 == "g{Z*m"
    var_14 = subjects_.token_set_ratio(a=var_13, b=var_13)
    assert var_14 == 100
    var_15 = -382
    assert var_15 == -382
    var_16 = -1
    assert var_16 == -1
    var_17 = subjects_.circular_shifts(a=var_15, b=var_10, c=var_16)
    assert var_17 == "[(-382, 43, -1), (43, -1, -382), (-1, -382, 43)]"
    var_18 = -3912
    assert var_18 == -3912
    var_19 = 110
    assert var_19 == 110
    var_20 = subjects_.realsorted(a=var_6, b=var_18, c=var_19)
    assert var_20 == "[-3912, 0, 110]"
    var_21 = '{TzY:A(vb"Nd=>NIj#'
    assert var_21 == '{TzY:A(vb"Nd=>NIj#'
    var_22 = "\x0cCi47*sH"
    assert var_22 == "\x0cCi47*sH"
    var_23 = subjects_.token_set_ratio(a=var_21, b=var_22)
    assert var_23 == 9
    var_24 = "_cWz"
    assert var_24 == "_cWz"
    var_25 = subjects_.token_set_ratio(a=var_24, b=var_8)
    assert var_25 == 0
    var_26 = 753
    assert var_26 == 753
    var_27 = subjects_.windowed(a=var_18, b=var_1, c=var_26)
    assert var_27 == "[(-3912, 0), (0, 753)]"
    var_28 = 1129
    assert var_28 == 1129
    var_29 = 0
    assert var_29 == 0
    var_30 = 2
    assert var_30 == 2
    var_31 = subjects_.index_humansorted(a=var_28, b=var_29, c=var_30)
    assert var_31 == "[1, 2, 0]"
    var_32 = 0
    assert var_32 == 0
    var_33 = 0
    assert var_33 == 0
    var_34 = subjects_.index_natsorted(a=var_32, b=var_33, c=var_5)
    assert var_34 == "[0, 1, 2]"
    var_35 = subjects_.circular_shifts(a=var_18, b=var_33, c=var_0)
    assert var_35 == "[(-3912, 0, 134), (0, 134, -3912), (134, -3912, 0)]"
    var_36 = 0
    assert var_36 == 0
    var_37 = -420
    assert var_37 == -420
    var_38 = subjects_.spy(a=var_36, b=var_37, c=var_0)
    assert var_38 == "[0]"
