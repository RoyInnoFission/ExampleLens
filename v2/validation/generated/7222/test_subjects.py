#  This file was automatically generated using Pynguin.

import sys
import subjects

subjects_ = sys.modules["subjects"]


def test_0():
    var_0 = 815
    assert var_0 == 815
    var_1 = subjects_.spy(a="u|XbVAoMiJ)c)n", b=set(), c=var_0)
    assert var_1 == "['u|XbVAoMiJ)c)n']"
    var_2 = "eAF*8yF\x0cF=\tJs_[\x0bR)6"
    assert var_2 == "eAF*8yF\x0cF=\tJs_[\x0bR)6"
    var_3 = "B-m"
    assert var_3 == "B-m"
    var_4 = subjects_.UWRatio(a=var_2, b=var_3)
    assert var_4 == 30
    var_5 = subjects_.humansorted(a=var_3, b=var_0, c=var_2)
    assert var_5 == "[815, 'B-m', 'eAF*8yF\\x0cF=\\tJs_[\\x0bR)6']"
