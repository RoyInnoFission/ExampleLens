"""Pure, typed wrappers. Each omits the option whose default is substituted externally."""
from thefuzz import fuzz as f
import more_itertools as m
import natsort as n

def token_sort_ratio(a: str,b: str)->int:
    return f.token_sort_ratio(a,b)

def partial_token_sort_ratio(a: str,b: str)->int:
    return f.partial_token_sort_ratio(a,b)

def token_set_ratio(a: str,b: str)->int:
    return f.token_set_ratio(a,b)

def partial_token_set_ratio(a: str,b: str)->int:
    return f.partial_token_set_ratio(a,b)

def QRatio(a: str,b: str)->int:
    return f.QRatio(a,b)

def WRatio(a: str,b: str)->int:
    return f.WRatio(a,b)

def UQRatio(a: str,b: str)->int:
    return f.UQRatio(a,b)

def UWRatio(a: str,b: str)->int:
    return f.UWRatio(a,b)

def is_sorted(a: int,b: int,c: int)->bool:
    return m.is_sorted([a,b,c])

def intersperse(a: int,b: int,c: int)->str:
    return str(list(m.intersperse(0,[a,b,c])))

def substrings_indexes(a: int,b: int,c: int)->str:
    return str(list(m.substrings_indexes([a,b,c])))

def windowed(a: int,b: int,c: int)->str:
    return str(list(m.windowed([a,b,c],2)))

def spy(a: int,b: int,c: int)->str:
    return str(m.spy([a,b,c])[0])

def circular_shifts(a: int,b: int,c: int)->str:
    return str(list(m.circular_shifts([a,b,c])))

def natsorted(a: int,b: int,c: int)->str:
    return str(n.natsorted([a,b,c]))

def index_natsorted(a: int,b: int,c: int)->str:
    return str(n.index_natsorted([a,b,c]))

def humansorted(a: int,b: int,c: int)->str:
    return str(n.humansorted([a,b,c]))

def index_humansorted(a: int,b: int,c: int)->str:
    return str(n.index_humansorted([a,b,c]))

def realsorted(a: int,b: int,c: int)->str:
    return str(n.realsorted([a,b,c]))

def index_realsorted(a: int,b: int,c: int)->str:
    return str(n.index_realsorted([a,b,c]))
