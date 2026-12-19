#  This file was automatically generated using Pynguin.

import sys
import subjects

subjects_ = sys.modules["subjects"]


def test_0():
    var_0 = ""
    assert var_0 == ""
    var_1 = "4s"
    assert var_1 == "4s"
    var_2 = subjects_.QRatio(a=var_0, b=var_1)
    assert var_2 == 0
    var_3 = subjects_.token_set_ratio(a=var_2, b=None)
    assert var_3 == 0
