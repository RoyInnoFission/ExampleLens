"""Functional regression check for a user-supplied extended grapheme iterator.
Use with a local test environment containing the Python package graphemeu.
"""
import unittest
def check_split(split):
    flag='\U0001F1EE\U0001F1F3'
    results=[]
    for prefix in ('','a','\n','\r\n','\t','Location:\n'):
        actual=list(split(prefix+flag))
        expected=list(split(prefix))+[flag]
        if ''.join(actual)!=prefix+flag or actual!=expected:
            results.append((prefix,actual,expected))
    return results
class FlagTest(unittest.TestCase):
    def test_flag_after_break(self):
        from grapheme import graphemes
        self.assertEqual(check_split(graphemes),[])
if __name__=='__main__':unittest.main()
