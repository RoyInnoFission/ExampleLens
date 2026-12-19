#  This file was automatically generated using Pynguin.

import pytest
import sys
import subjects

subjects_ = sys.modules["subjects"]


@pytest.mark.xfail(strict=True)
def test_0():
    var_0 = "ZV8r"
    assert var_0 == "ZV8r"
    var_1 = subjects_.token_set_ratio(a="Ej\\Dff8rv*&WU", b=var_0)
    assert var_1 == 25
    var_2 = subjects_.UQRatio
    var_3 = 42
    assert var_3 == 42
    var_4 = -404
    assert var_4 == -404
    subjects_.natsorted(a=var_2, b=var_3, c=var_4)
