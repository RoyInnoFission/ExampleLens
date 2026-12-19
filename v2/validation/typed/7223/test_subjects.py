#  This file was automatically generated using Pynguin.

import sys
import subjects

subjects_ = sys.modules["subjects"]


def test_0():
    var_0 = -2121
    assert var_0 == -2121
    var_1 = subjects_.is_sorted(a=var_0, b=var_0, c=var_0)
    assert var_1 is True
    var_2 = -1677
    assert var_2 == -1677
    var_3 = -3436
    assert var_3 == -3436
    var_4 = subjects_.spy(a=var_2, b=var_2, c=var_3)
    assert var_4 == "[-1677]"
    var_5 = "b{o\tVC>T\r^VVl.4"
    assert var_5 == "b{o\tVC>T\r^VVl.4"
    var_6 = subjects_.token_sort_ratio(a=var_4, b=var_5)
    assert var_6 == 0
    var_7 = 2
    assert var_7 == 2
    var_8 = subjects_.index_humansorted(a=var_1, b=var_3, c=var_7)
    assert var_8 == "[1, 0, 2]"
    var_9 = "^ga)9UG\x0b>x"
    assert var_9 == "^ga)9UG\x0b>x"
    var_10 = subjects_.UWRatio(a=var_5, b=var_9)
    assert var_10 == 30
    var_11 = 0
    assert var_11 == 0
    var_12 = subjects_.spy(a=var_0, b=var_3, c=var_11)
    assert var_12 == "[-2121]"
    var_13 = 2248
    assert var_13 == 2248
    var_14 = subjects_.windowed(a=var_13, b=var_2, c=var_0)
    assert var_14 == "[(2248, -1677), (-1677, -2121)]"
    var_15 = 995
    assert var_15 == 995
    var_16 = subjects_.natsorted(a=var_15, b=var_2, c=var_10)
    assert var_16 == "[-1677, 30, 995]"
    var_17 = subjects_.token_set_ratio(a=var_9, b=var_9)
    assert var_17 == 100
    var_18 = '"GYgis'
    assert var_18 == '"GYgis'
    var_19 = subjects_.QRatio(a=var_9, b=var_18)
    assert var_19 == 29
    var_20 = "@b$~p-"
    assert var_20 == "@b$~p-"
    var_21 = '*A7=8;a`:d"'
    assert var_21 == '*A7=8;a`:d"'
    var_22 = subjects_.partial_token_set_ratio(a=var_20, b=var_21)
    assert var_22 == 33
    var_23 = subjects_.QRatio(a=var_21, b=var_9)
    assert var_23 == 33
    var_24 = ""
    assert var_24 == ""
    var_25 = "'[~=A\x0b+\"N#'"
    assert var_25 == "'[~=A\x0b+\"N#'"
    var_26 = subjects_.token_sort_ratio(a=var_24, b=var_25)
    assert var_26 == 0
    var_27 = subjects_.index_natsorted(a=var_13, b=var_6, c=var_1)
    assert var_27 == "[1, 2, 0]"
    var_28 = 2027
    assert var_28 == 2027
    var_29 = subjects_.realsorted(a=var_28, b=var_22, c=var_15)
    assert var_29 == "[33, 995, 2027]"
    var_30 = "wV\x0b|92"
    assert var_30 == "wV\x0b|92"
    var_31 = "izf6iQ16,"
    assert var_31 == "izf6iQ16,"
    var_32 = subjects_.QRatio(a=var_30, b=var_31)
    assert var_32 == 0
    var_33 = "_Qo7Q"
    assert var_33 == "_Qo7Q"
    var_34 = subjects_.WRatio(a=var_31, b=var_33)
    assert var_34 == 20


def test_1():
    var_0 = 0
    assert var_0 == 0
    var_1 = 0
    assert var_1 == 0
    var_2 = subjects_.circular_shifts(a=var_0, b=var_1, c=var_1)
    assert var_2 == "[(0, 0, 0), (0, 0, 0), (0, 0, 0)]"
    var_3 = "0A0\x0br7'@WH\\L1(Bf:_"
    assert var_3 == "0A0\x0br7'@WH\\L1(Bf:_"
    var_4 = subjects_.QRatio(a=var_3, b=var_2)
    assert var_4 == 30
    var_5 = 2
    assert var_5 == 2
    var_6 = -1362
    assert var_6 == -1362
    var_7 = subjects_.intersperse(a=var_4, b=var_5, c=var_6)
    assert var_7 == "[30, 0, 2, 0, -1362]"
    var_8 = 2085
    assert var_8 == 2085
    var_9 = 288
    assert var_9 == 288
    var_10 = subjects_.index_realsorted(a=var_8, b=var_9, c=var_5)
    assert var_10 == "[2, 1, 0]"
    var_11 = subjects_.index_realsorted(a=var_6, b=var_8, c=var_9)
    assert var_11 == "[0, 2, 1]"
    var_12 = ":gkhcwwE9Vm,WE"
    assert var_12 == ":gkhcwwE9Vm,WE"
    var_13 = "Kr3e<"
    assert var_13 == "Kr3e<"
    var_14 = subjects_.partial_token_sort_ratio(a=var_12, b=var_13)
    assert var_14 == 25
    var_15 = -1571
    assert var_15 == -1571
    var_16 = subjects_.spy(a=var_14, b=var_15, c=var_4)
    assert var_16 == "[25]"
    var_17 = subjects_.UQRatio(a=var_12, b=var_11)
    assert var_17 == 10
    var_18 = -2145
    assert var_18 == -2145
    var_19 = -1
    assert var_19 == -1
    var_20 = subjects_.index_humansorted(a=var_18, b=var_8, c=var_19)
    assert var_20 == "[0, 2, 1]"


def test_2():
    var_0 = "NQ1c_D[s=OP\r_r"
    assert var_0 == "NQ1c_D[s=OP\r_r"
    var_1 = subjects_.token_set_ratio(a=var_0, b=var_0)
    assert var_1 == 100
    var_2 = "~5/ROU`wbX"
    assert var_2 == "~5/ROU`wbX"
    var_3 = subjects_.token_set_ratio(a=var_0, b=var_2)
    assert var_3 == 17
    var_4 = subjects_.UQRatio(a=var_2, b=var_0)
    assert var_4 == 17
    var_5 = 294
    assert var_5 == 294
    var_6 = 2
    assert var_6 == 2
    var_7 = 0
    assert var_7 == 0
    var_8 = subjects_.humansorted(a=var_5, b=var_6, c=var_7)
    assert var_8 == "[0, 2, 294]"


def test_3():
    var_0 = -476
    assert var_0 == -476
    var_1 = subjects_.index_humansorted(a=var_0, b=var_0, c=var_0)
    assert var_1 == "[0, 1, 2]"
    var_2 = 2239
    assert var_2 == 2239
    var_3 = 1161
    assert var_3 == 1161
    var_4 = subjects_.circular_shifts(a=var_2, b=var_3, c=var_2)
    assert var_4 == "[(2239, 1161, 2239), (1161, 2239, 2239), (2239, 2239, 1161)]"
    var_5 = "t"
    assert var_5 == "t"
    var_6 = "\x0cAj'o7V??+=I:Tt\"u2."
    assert var_6 == "\x0cAj'o7V??+=I:Tt\"u2."
    var_7 = subjects_.UWRatio(a=var_5, b=var_6)
    assert var_7 == 60
    var_8 = 0
    assert var_8 == 0
    var_9 = subjects_.index_realsorted(a=var_0, b=var_8, c=var_8)
    assert var_9 == "[0, 1, 2]"
    var_10 = "myT_,IOae^\tcE@Eq"
    assert var_10 == "myT_,IOae^\tcE@Eq"
    var_11 = subjects_.UQRatio(a=var_6, b=var_10)
    assert var_11 == 24
    var_12 = 2
    assert var_12 == 2
    var_13 = subjects_.humansorted(a=var_11, b=var_12, c=var_12)
    assert var_13 == "[2, 2, 24]"
    var_14 = subjects_.is_sorted(a=var_12, b=var_11, c=var_11)
    assert var_14 is True
    var_15 = "UudJWKG(1F~"
    assert var_15 == "UudJWKG(1F~"
    var_16 = subjects_.QRatio(a=var_15, b=var_6)
    assert var_16 == 7
    var_17 = "Jt\\0q{5d;@-j$|Jes~"
    assert var_17 == "Jt\\0q{5d;@-j$|Jes~"
    var_18 = "fgUp"
    assert var_18 == "fgUp"
    var_19 = subjects_.partial_token_set_ratio(a=var_17, b=var_18)
    assert var_19 == 0


def test_4():
    var_0 = "l`yV(\\}Z"
    assert var_0 == "l`yV(\\}Z"
    var_1 = subjects_.QRatio(a=var_0, b=var_0)
    assert var_1 == 100


def test_5():
    var_0 = 726
    assert var_0 == 726
    var_1 = -2768
    assert var_1 == -2768
    var_2 = -175
    assert var_2 == -175
    var_3 = subjects_.substrings_indexes(a=var_0, b=var_1, c=var_2)
    assert (
        var_3
        == "[([726], 0, 1), ([-2768], 1, 2), ([-175], 2, 3), ([726, -2768], 0, 2), ([-2768, -175], 1, 3), ([726, -2768, -175], 0, 3)]"
    )
    var_4 = subjects_.QRatio(a=var_3, b=var_3)
    assert var_4 == 100
    var_5 = "v3XBk"
    assert var_5 == "v3XBk"
    var_6 = subjects_.QRatio(a=var_3, b=var_5)
    assert var_6 == 2
    var_7 = 3176
    assert var_7 == 3176
    var_8 = subjects_.realsorted(a=var_7, b=var_4, c=var_7)
    assert var_8 == "[100, 3176, 3176]"
    var_9 = 'Cg`Mvl\n\\d"`cfp{{rH'
    assert var_9 == 'Cg`Mvl\n\\d"`cfp{{rH'
    var_10 = subjects_.partial_token_sort_ratio(a=var_9, b=var_9)
    assert var_10 == 100
    var_11 = 2
    assert var_11 == 2
    var_12 = 0
    assert var_12 == 0
    var_13 = 1276
    assert var_13 == 1276
    var_14 = subjects_.spy(a=var_11, b=var_12, c=var_13)
    assert var_14 == "[2]"
    var_15 = -1
    assert var_15 == -1
    var_16 = -615
    assert var_16 == -615
    var_17 = subjects_.index_humansorted(a=var_15, b=var_16, c=var_1)
    assert var_17 == "[2, 1, 0]"
    var_18 = -5145
    assert var_18 == -5145
    var_19 = subjects_.index_realsorted(a=var_1, b=var_18, c=var_11)
    assert var_19 == "[1, 0, 2]"
    var_20 = subjects_.WRatio(a=var_14, b=var_5)
    assert var_20 == 0
    var_21 = 2
    assert var_21 == 2
    var_22 = -1
    assert var_22 == -1
    var_23 = subjects_.is_sorted(a=var_21, b=var_21, c=var_22)
    assert var_23 is False
    var_24 = "*O*fGI}3u!Y"
    assert var_24 == "*O*fGI}3u!Y"
    var_25 = subjects_.token_sort_ratio(a=var_24, b=var_17)
    assert var_25 == 27
    var_26 = subjects_.index_realsorted(a=var_15, b=var_21, c=var_1)
    assert var_26 == "[2, 0, 1]"
    var_27 = "uAKk"
    assert var_27 == "uAKk"
    var_28 = "~$c\rW\t]<G"
    assert var_28 == "~$c\rW\t]<G"
    var_29 = subjects_.UQRatio(a=var_27, b=var_28)
    assert var_29 == 0
    var_30 = '"`sl:yk[a$'
    assert var_30 == '"`sl:yk[a$'
    var_31 = subjects_.partial_token_sort_ratio(a=var_5, b=var_30)
    assert var_31 == 20
    var_32 = -1974
    assert var_32 == -1974
    var_33 = 511
    assert var_33 == 511
    var_34 = subjects_.humansorted(a=var_32, b=var_33, c=var_31)
    assert var_34 == "[-1974, 20, 511]"
