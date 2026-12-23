import unittest
from decimal import Decimal
from tool import analyze


class Tests(unittest.TestCase):
    def p(self,entries,mark=110):
        return {"fills":[{"id":str(i),"symbol":"X","timestamp":f"2026-01-01T10:00:0{i}Z","side":s,"quantity":q,"price":p} for i,(s,q,p) in enumerate(entries)],"marks":{"X":mark}}
    def test_weighted(self):
        r=analyze(self.p([("BUY",2,100),("BUY",1,106)]))["positions"]["X"];self.assertEqual(r["average_price"],Decimal(102))
    def test_partial(self):
        r=analyze(self.p([("BUY",3,100),("SELL",1,120)]))["positions"]["X"];self.assertEqual(r["realized_gross"],Decimal(20));self.assertEqual(r["unrealized_gross"],Decimal(20))
    def test_short(self):
        r=analyze(self.p([("SELL",3,120),("BUY",1,110)]))["positions"]["X"];self.assertEqual(r["realized_gross"],Decimal(10));self.assertEqual(r["unrealized_gross"],Decimal(20))
    def test_flip(self):
        r=analyze(self.p([("BUY",3,100),("SELL",5,120)]))["positions"]["X"];self.assertEqual(r["quantity"],Decimal(-2));self.assertEqual(r["average_price"],Decimal(120))
    def test_close(self):
        r=analyze(self.p([("BUY",2,100),("SELL",2,120)]))["positions"]["X"];self.assertIsNone(r["average_price"]);self.assertEqual(r["realized_gross"],Decimal(40))
    def test_fees(self):
        p=self.p([("BUY",2,100)]);p["fills"][0]["fees"]=1
        self.assertEqual(analyze(p)["positions"]["X"]["total_net"],Decimal(19))
    def test_missing_mark(self):
        p=self.p([("BUY",2,100)]);p["marks"]={}
        self.assertIsNone(analyze(p)["positions"]["X"]["total_net"])
    def test_time(self):
        p=self.p([("BUY",2,100),("SELL",1,110)]);p["fills"].reverse()
        with self.assertRaises(ValueError): analyze(p)
