import unittest
from pathlib import Path
from life import binding_matches
class BindingMatches(unittest.TestCase):
    def test_expected_and_stale(self):
        start=Path('/tmp/tux install/start.sh')
        def b(arg): return {'dispatcher':'exec','arg':arg}
        self.assertTrue(binding_matches(b("bash '/tmp/tux install/start.sh' --toy ball"),start,'B'))
        self.assertFalse(binding_matches(b("bash '/tmp/tux install/start.sh' --toy fish"),start,'B'))
        self.assertFalse(binding_matches(b("bash /tmp/tux-desktop-pet/start.sh --toy ball"),start,'B'))
        self.assertFalse(binding_matches(b("bash '/tmp/tux install/start.sh' --toy ball; echo x"),start,'B'))
        self.assertFalse(binding_matches(b("other-tux-desktop-pet --wardrobe"),start,'A'))
if __name__=='__main__':unittest.main()
