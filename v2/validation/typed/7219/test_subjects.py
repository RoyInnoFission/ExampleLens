#  This file was automatically generated using Pynguin.

import sys
import subjects

subjects_ = sys.modules["subjects"]


def test_0():
    var_0 = -2702
    assert var_0 == -2702
    var_1 = 606
    assert var_1 == 606
    var_2 = -1231
    assert var_2 == -1231
    var_3 = subjects_.natsorted(a=var_0, b=var_1, c=var_2)
    assert var_3 == "[-2702, -1231, 606]"
    var_4 = "x1F)b+6FYqcpF<\nSH+"
    assert var_4 == "x1F)b+6FYqcpF<\nSH+"
    var_5 = "suUp$ rg"
    assert var_5 == "suUp$ rg"
    var_6 = subjects_.token_sort_ratio(a=var_4, b=var_5)
    assert var_6 == 17
    var_7 = 2860
    assert var_7 == 2860
    var_8 = subjects_.circular_shifts(a=var_7, b=var_6, c=var_2)
    assert var_8 == "[(2860, 17, -1231), (17, -1231, 2860), (-1231, 2860, 17)]"
    var_9 = "8)M)"
    assert var_9 == "8)M)"
    var_10 = subjects_.partial_token_set_ratio(a=var_9, b=var_4)
    assert var_10 == 33
    var_11 = "nv!Wb>5k"
    assert var_11 == "nv!Wb>5k"
    var_12 = subjects_.UQRatio(a=var_8, b=var_11)
    assert var_12 == 7


def test_1():
    var_0 = 2422
    assert var_0 == 2422
    var_1 = -3151
    assert var_1 == -3151
    var_2 = 0
    assert var_2 == 0
    var_3 = subjects_.spy(a=var_0, b=var_1, c=var_2)
    assert var_3 == "[2422]"
    var_4 = "dySqTd'|(+tZ$^3*"
    assert var_4 == "dySqTd'|(+tZ$^3*"
    var_5 = subjects_.partial_token_sort_ratio(a=var_4, b=var_3)
    assert var_5 == 0
    var_6 = -5081
    assert var_6 == -5081
    var_7 = 2
    assert var_7 == 2
    var_8 = 664
    assert var_8 == 664
    var_9 = subjects_.index_humansorted(a=var_6, b=var_7, c=var_8)
    assert var_9 == "[0, 1, 2]"
    var_10 = -2840
    assert var_10 == -2840
    var_11 = 52
    assert var_11 == 52
    var_12 = subjects_.is_sorted(a=var_10, b=var_11, c=var_5)
    assert var_12 is False
    var_13 = 0
    assert var_13 == 0
    var_14 = 341
    assert var_14 == 341
    var_15 = subjects_.index_realsorted(a=var_13, b=var_14, c=var_14)
    assert var_15 == "[0, 1, 2]"


def test_2():
    var_0 = "<iUk^bM"
    assert var_0 == "<iUk^bM"
    var_1 = ";C`ud"
    assert var_1 == ";C`ud"
    var_2 = subjects_.token_set_ratio(a=var_0, b=var_1)
    assert var_2 == 40
    var_3 = 1095
    assert var_3 == 1095
    var_4 = -4894
    assert var_4 == -4894
    var_5 = subjects_.substrings_indexes(a=var_3, b=var_4, c=var_3)
    assert (
        var_5
        == "[([1095], 0, 1), ([-4894], 1, 2), ([1095], 2, 3), ([1095, -4894], 0, 2), ([-4894, 1095], 1, 3), ([1095, -4894, 1095], 0, 3)]"
    )


def test_3():
    var_0 = 2
    assert var_0 == 2
    var_1 = 1
    assert var_1 == 1
    var_2 = subjects_.humansorted(a=var_0, b=var_0, c=var_1)
    assert var_2 == "[1, 2, 2]"
    var_3 = 'cqq\nlGDX//!V\tk&XZ"U'
    assert var_3 == 'cqq\nlGDX//!V\tk&XZ"U'
    var_4 = "b62qed`s?D[8x6!fm%"
    assert var_4 == "b62qed`s?D[8x6!fm%"
    var_5 = subjects_.partial_token_set_ratio(a=var_3, b=var_4)
    assert var_5 == 30


def test_4():
    var_0 = "uOzB8"
    assert var_0 == "uOzB8"
    var_1 = "\t6E)l[V;/lSFtpFdZA"
    assert var_1 == "\t6E)l[V;/lSFtpFdZA"
    var_2 = subjects_.WRatio(a=var_0, b=var_1)
    assert var_2 == 20
    var_3 = 348
    assert var_3 == 348
    var_4 = 0
    assert var_4 == 0
    var_5 = subjects_.index_natsorted(a=var_2, b=var_3, c=var_4)
    assert var_5 == "[2, 0, 1]"
    var_6 = -701
    assert var_6 == -701
    var_7 = 2
    assert var_7 == 2
    var_8 = -1238
    assert var_8 == -1238
    var_9 = subjects_.index_humansorted(a=var_6, b=var_7, c=var_8)
    assert var_9 == "[2, 0, 1]"
    var_10 = 3
    assert var_10 == 3
    var_11 = 2
    assert var_11 == 2
    var_12 = subjects_.spy(a=var_10, b=var_8, c=var_11)
    assert var_12 == "[3]"
    var_13 = 1840
    assert var_13 == 1840
    var_14 = subjects_.index_natsorted(a=var_13, b=var_4, c=var_8)
    assert var_14 == "[2, 1, 0]"
    var_15 = "GhCHD#Y7ts"
    assert var_15 == "GhCHD#Y7ts"
    var_16 = "I\x0c$npR\rI &$Y622VJ"
    assert var_16 == "I\x0c$npR\rI &$Y622VJ"
    var_17 = subjects_.partial_token_set_ratio(a=var_15, b=var_16)
    assert var_17 == 20
    var_18 = subjects_.QRatio(a=var_9, b=var_0)
    assert var_18 == 0
    var_19 = 2702
    assert var_19 == 2702
    var_20 = subjects_.spy(a=var_10, b=var_3, c=var_19)
    assert var_20 == "[3]"
    var_21 = -3370
    assert var_21 == -3370
    var_22 = subjects_.index_natsorted(a=var_3, b=var_3, c=var_21)
    assert var_22 == "[2, 0, 1]"
    var_23 = -3247
    assert var_23 == -3247
    var_24 = subjects_.intersperse(a=var_2, b=var_11, c=var_23)
    assert var_24 == "[20, 0, 2, 0, -3247]"


def test_5():
    var_0 = 484
    assert var_0 == 484
    var_1 = -1708
    assert var_1 == -1708
    var_2 = subjects_.circular_shifts(a=var_0, b=var_0, c=var_1)
    assert var_2 == "[(484, 484, -1708), (484, -1708, 484), (-1708, 484, 484)]"
    var_3 = 1
    assert var_3 == 1
    var_4 = subjects_.is_sorted(a=var_0, b=var_0, c=var_3)
    assert var_4 is False
    var_5 = -2221
    assert var_5 == -2221
    var_6 = subjects_.is_sorted(a=var_3, b=var_3, c=var_5)
    assert var_6 is False
    var_7 = "4X{\x0bYE!"
    assert var_7 == "4X{\x0bYE!"
    var_8 = "\x0bf\\uzfLCrHM\x0bU\x0b0}"
    assert var_8 == "\x0bf\\uzfLCrHM\x0bU\x0b0}"
    var_9 = subjects_.UWRatio(a=var_7, b=var_8)
    assert var_9 == 30
    var_10 = "t3&h]SI;\t1F6LuSIQt3"
    assert var_10 == "t3&h]SI;\t1F6LuSIQt3"
    var_11 = subjects_.UWRatio(a=var_10, b=var_10)
    assert var_11 == 100
    var_12 = "pSp$ST[mm\rog#A1zg"
    assert var_12 == "pSp$ST[mm\rog#A1zg"
    var_13 = "Pp5=\x0bO<zHEkA$7 SQ~"
    assert var_13 == "Pp5=\x0bO<zHEkA$7 SQ~"
    var_14 = subjects_.UWRatio(a=var_12, b=var_13)
    assert var_14 == 40
    var_15 = -550
    assert var_15 == -550
    var_16 = -3470
    assert var_16 == -3470
    var_17 = subjects_.index_natsorted(a=var_14, b=var_15, c=var_16)
    assert var_17 == "[2, 1, 0]"
    var_18 = 0
    assert var_18 == 0
    var_19 = 2
    assert var_19 == 2
    var_20 = 2
    assert var_20 == 2
    var_21 = subjects_.humansorted(a=var_18, b=var_19, c=var_20)
    assert var_21 == "[0, 2, 2]"
    var_22 = subjects_.windowed(a=var_11, b=var_0, c=var_11)
    assert var_22 == "[(100, 484), (484, 100)]"


def test_6():
    var_0 = -4287
    assert var_0 == -4287
    var_1 = subjects_.realsorted(a=var_0, b=var_0, c=var_0)
    assert var_1 == "[-4287, -4287, -4287]"
    var_2 = 1475
    assert var_2 == 1475
    var_3 = subjects_.humansorted(a=var_2, b=var_0, c=var_0)
    assert var_3 == "[-4287, -4287, 1475]"
    var_4 = subjects_.token_set_ratio(a=var_3, b=var_1)
    assert var_4 == 100
    var_5 = 399
    assert var_5 == 399
    var_6 = -1941
    assert var_6 == -1941
    var_7 = subjects_.spy(a=var_5, b=var_2, c=var_6)
    assert var_7 == "[399]"
    var_8 = 210
    assert var_8 == 210
    var_9 = subjects_.natsorted(a=var_4, b=var_8, c=var_0)
    assert var_9 == "[-4287, 100, 210]"
    var_10 = "f9#"
    assert var_10 == "f9#"
    var_11 = "+%CzhREj\\Dff"
    assert var_11 == "+%CzhREj\\Dff"
    var_12 = subjects_.UWRatio(a=var_10, b=var_11)
    assert var_12 == 45
    var_13 = subjects_.token_set_ratio(a=var_9, b=var_1)
    assert var_13 == 100
    var_14 = 2380
    assert var_14 == 2380
    var_15 = 2568
    assert var_15 == 2568
    var_16 = subjects_.index_natsorted(a=var_14, b=var_8, c=var_15)
    assert var_16 == "[1, 0, 2]"
    var_17 = 725
    assert var_17 == 725
    var_18 = -1727
    assert var_18 == -1727
    var_19 = 2041
    assert var_19 == 2041
    var_20 = subjects_.natsorted(a=var_17, b=var_18, c=var_19)
    assert var_20 == "[-1727, 725, 2041]"
    var_21 = "\rjf1kU{*^vawlqojd"
    assert var_21 == "\rjf1kU{*^vawlqojd"
    var_22 = subjects_.partial_token_sort_ratio(a=var_21, b=var_7)
    assert var_22 == 0
    var_23 = 0
    assert var_23 == 0
    var_24 = subjects_.realsorted(a=var_4, b=var_15, c=var_23)
    assert var_24 == "[0, 100, 2568]"
    var_25 = subjects_.partial_token_sort_ratio(a=var_9, b=var_10)
    assert var_25 == 0
    var_26 = '"\\t@K'
    assert var_26 == '"\\t@K'
    var_27 = subjects_.QRatio(a=var_26, b=var_26)
    assert var_27 == 100
    var_28 = -748
    assert var_28 == -748
    var_29 = subjects_.realsorted(a=var_28, b=var_18, c=var_12)
    assert var_29 == "[-1727, -748, 45]"
    var_30 = 0
    assert var_30 == 0
    var_31 = 1
    assert var_31 == 1
    var_32 = subjects_.index_realsorted(a=var_5, b=var_30, c=var_31)
    assert var_32 == "[1, 2, 0]"
    var_33 = subjects_.token_sort_ratio(a=var_32, b=var_16)
    assert var_33 == 100


def test_7():
    var_0 = "P]t^%in\\"
    assert var_0 == "P]t^%in\\"
    var_1 = subjects_.partial_token_set_ratio(a=var_0, b=var_0)
    assert var_1 == 100
    var_2 = 2811
    assert var_2 == 2811
    var_3 = subjects_.index_realsorted(a=var_1, b=var_2, c=var_2)
    assert var_3 == "[0, 1, 2]"
    var_4 = "aZ=@e'nw,"
    assert var_4 == "aZ=@e'nw,"
    var_5 = subjects_.token_set_ratio(a=var_4, b=var_0)
    assert var_5 == 31
    var_6 = -1620
    assert var_6 == -1620
    var_7 = subjects_.index_realsorted(a=var_5, b=var_1, c=var_6)
    assert var_7 == "[2, 0, 1]"
    var_8 = "oT:GVXCP\rM,\x0b5J;5YL"
    assert var_8 == "oT:GVXCP\rM,\x0b5J;5YL"
    var_9 = subjects_.partial_token_set_ratio(a=var_8, b=var_7)
    assert var_9 == 40
    var_10 = "-j\x0c^>a].\x0cP#"
    assert var_10 == "-j\x0c^>a].\x0cP#"
    var_11 = subjects_.token_sort_ratio(a=var_10, b=var_7)
    assert var_11 == 40
    var_12 = 1085
    assert var_12 == 1085
    var_13 = subjects_.humansorted(a=var_2, b=var_12, c=var_2)
    assert var_13 == "[1085, 2811, 2811]"
