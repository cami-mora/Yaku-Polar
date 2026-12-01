import unittest
from src.graphics import line_pixels,circle_pixels,scan_spans,bezier_points
from niveles import points_for
from src.puzzles import FloorOne

class Tests(unittest.TestCase):
    def test_lines(self):
        for b in [(0,0),(7,3),(3,7),(-7,3),(-3,-7),(7,-3),(0,7)]:
            p=line_pixels((0,0),b);self.assertEqual(p[0],(0,0));self.assertEqual(p[-1],b)
            self.assertEqual(len(p),max(map(abs,b))+1)
            self.assertTrue(all(max(abs(x-u),abs(y-v))==1 for (x,y),(u,v) in zip(p,p[1:])))
    def test_circle(self):
        p=circle_pixels(20)
        for x,y in p:self.assertIn((-y,x),p)
        self.assertIn((20,0),p);self.assertIn((0,20),p)
    def test_scanline(self):
        self.assertEqual(scan_spans(((0,0),(4,0),(4,3),(0,3))),((0,0,4,1),(0,1,4,1),(0,2,4,1)))
    def test_bezier(self):
        p=bezier_points(((0,0),(0,8),(8,8),(8,0)),8)
        self.assertEqual((p[0],p[4],p[-1]),((0,0),(4,6),(8,0)))
    def test_levels(self):
        self.assertEqual([len(points_for(i)) for i in (1,2,3)],[7,6,7]);self.assertEqual(len(points_for(2,'Archivos')),4);self.assertEqual(len(points_for(2,'Herramientas')),5)
    def test_floor_one(self):
        f=FloorOne();self.assertFalse(f.solve_symbols([0,1,3,2]));self.assertTrue(f.solve_symbols([2,1,0,3]));f.elixir=True;self.assertTrue(f.reveal(0));self.assertTrue(f.reveal(1));self.assertTrue(f.solve_photos([0,1,2,3]))
if __name__=='__main__':unittest.main()
