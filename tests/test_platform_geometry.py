import unittest
from toy import client_platform, visible_platforms
class PlatformGeometry(unittest.TestCase):
    def test_nonpositive_height(self):
        m={'id':1,'x':0,'y':0}
        c={'mapped':True,'workspace':{'id':1},'monitor':1,'at':[10,20],'size':[100,0],'address':'0x1'}
        for h in (0,-1):
            c['size'][1]=h
            self.assertIsNone(client_platform(c,m,1))
        c['size'][1]=50
        self.assertEqual(client_platform(c,m,1)['w'],100)
    def test_covered_windows(self):
        m={'id':1,'x':-1920,'y':0,'width':3840,'height':2160,'scale':2,'reserved':[0,40,0,0]}
        def window(address,x,y,w,h,**extra):
            return dict(mapped=True,hidden=False,workspace={'id':1},monitor=1,at=[x-1920,y],size=[w,h],address=address,**extra)
        left=window('left',10,550,940,500,focusHistoryID=1)
        right=window('right',970,550,940,500,focusHistoryID=2)
        browser=window('browser',0,0,1920,1080,fullscreen=2,focusHistoryID=0)
        self.assertEqual([p['id'] for p in visible_platforms([left,right,browser],m,1)],['browser'])
        browser.update(fullscreen=1,at=[-1910,50],size=[1900,1020])
        self.assertEqual([p['id'] for p in visible_platforms([left,right,browser],m,1)],['browser'])
        browser['fullscreen']=0
        self.assertEqual([p['id'] for p in visible_platforms([left,right,browser],m,1)],['browser'])
        browser['size']=[800,400]
        self.assertEqual([p['id'] for p in visible_platforms([left,right,browser],m,1)],['left','right','browser'])
        browser.update(hidden=True,fullscreen=2)
        self.assertEqual([p['id'] for p in visible_platforms([left,right,browser],m,1)],['left','right'])
        browser.update(hidden=False,workspace={'id':2})
        self.assertEqual([p['id'] for p in visible_platforms([left,right,browser],m,1)],['left','right'])
if __name__=='__main__':unittest.main()
