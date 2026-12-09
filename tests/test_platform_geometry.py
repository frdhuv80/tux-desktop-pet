import unittest
from toy import client_platform
class PlatformGeometry(unittest.TestCase):
    def test_nonpositive_height(self):
        m={'id':1,'x':0,'y':0}
        c={'mapped':True,'workspace':{'id':1},'monitor':1,'at':[10,20],'size':[100,0],'address':'0x1'}
        for h in (0,-1):
            c['size'][1]=h
            self.assertIsNone(client_platform(c,m,1))
        c['size'][1]=50
        self.assertEqual(client_platform(c,m,1)['w'],100)
if __name__=='__main__':unittest.main()
