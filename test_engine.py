import unittest, json, math
from datetime import date,timedelta
from unittest.mock import patch
import engine

class EngineTests(unittest.TestCase):
    def test_demo_and_routing(self):
        a=engine.analyze({'scenario':'balanced'}); b=engine.analyze({'scenario':'volatile'})
        self.assertTrue(a['synthetic']); self.assertFalse(a['triggers']); self.assertNotIn('S1',a['evidence']); self.assertIn('S1',b['evidence']); self.assertGreater(b['evidence']['R1']['volatility'],a['evidence']['R1']['volatility']); self.assertTrue(all(b['checks'].values())); json.dumps(b,allow_nan=False)
    def test_flat_series(self):
        p=[100]*300; self.assertEqual(engine.technical(p)['rsi14'],50); self.assertEqual(engine.risk(p)['volatility'],0); self.assertEqual(engine.risk(p)['max_drawdown'],0)
    def test_rising_and_falling(self):
        self.assertEqual(engine.technical(list(range(1,301)))['rsi14'],100); self.assertEqual(engine.technical(list(range(301,1,-1)))['rsi14'],0); self.assertAlmostEqual(engine.drawdown([100,120,90,105]),-.25)
    def test_short_series(self):
        self.assertIsNone(engine.technical(list(range(1,31)))['sma200']); self.assertFalse(engine.backtest([100]*100)['available'])
    def test_csv_and_missing_fundamentals(self):
        rows=['Date,Close']+[f'{date.today()-timedelta(days=50-i)},{100+i}' for i in range(40)]; rows+=['broken,2',rows[1]]
        d=engine.analyze({'mode':'csv','ticker':'TEST','csv':'\n'.join(rows)}); self.assertEqual(d['evidence']['D1']['invalid'],1); self.assertEqual(d['evidence']['D1']['duplicates'],1); self.assertEqual(d['evidence']['F1']['coverage'],0); self.assertFalse(d['evidence']['B1']['available']); self.assertFalse(d['synthetic']); self.assertIsNone(d['evidence']['F1']['fcf_yield'])
    def test_bad_input(self):
        for p in [{'ticker':'<script>'},{'mode':'csv','csv':'Date,Close\n2020-01-01,12'},{'period':'wrong'},{'mode':'bad'}]:
            with self.assertRaises(engine.DataError): engine.analyze(p)
    def test_live_failure_no_fallback(self):
        with patch('engine.load_live',side_effect=engine.DataError('unavailable')):
            with self.assertRaises(engine.DataError): engine.analyze({'mode':'live'})
    def test_ai_failure_fallback(self):
        with patch('engine.llm_call',side_effect=RuntimeError('provider down')):
            d=engine.analyze({'ai':True}); self.assertIn('unavailable',d['ai_status']); self.assertTrue(d['findings']); self.assertFalse(d['ai'])
    def test_ai_roles(self):
        with patch('engine.llm_call',return_value=[{'text':'Test','evidence':['T1']}]):
            d=engine.analyze({'ai':True}); self.assertEqual(len(d['ai']),2)
    def test_backtest_lag_and_cost(self):
        p=list(range(100,500)); k=engine.backtest(p); self.assertTrue(k['available']); self.assertEqual(k['turnovers'],1); self.assertEqual(k['strategy_return'],k['buy_hold_return']); self.assertEqual(k['cost_bps'],10)
    def test_relative_identical(self):
        rows=engine.demo()['rows']; b=engine.relative(rows,rows); self.assertEqual(b['beta'],1); self.assertEqual(b['correlation'],1); self.assertEqual(b['excess_return'],0)
    def test_scenario_order(self):
        s=engine.stress([100+i%5 for i in range(100)]); self.assertLessEqual(s['p05'],s['p50']); self.assertLessEqual(s['p50'],s['p95']); self.assertEqual(s['runs'],1200)
if __name__=='__main__': unittest.main(verbosity=2)
