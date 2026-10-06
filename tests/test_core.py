import unittest
import numpy as np
import pandas as pd
from src.scenarios import summarize,uniform_threshold,condition,paths,turnout_share
from src.model import BayesianModel,feature_rows
from src.data import EV,party_group
from src.polls import update

class ElectoralTests(unittest.TestCase):
    def test_electoral_tie_not_assigned_to_candidate(self):
        r=summarize(np.array([[1.,-1.]]),[269,269],270)
        self.assertEqual(r['unresolved_probability'],1)
        self.assertEqual(r['dem_win_probability'],0)

    def test_senate_held_seats_and_vp(self):
        r=summarize(np.array([[1.,-1.]]),[1,1],51,held=49,other_held=49)
        self.assertEqual(r['dem_total_interval_90'][1],50)
        self.assertEqual(r['rep_win_probability'],1)

    def test_weighted_swing_threshold(self):
        m=np.array([[5.,-2.,-7.],[3.,-4.,-8.]])
        t=uniform_threshold(m,[6,4,2],7)['threshold_interval_90']
        self.assertAlmostEqual(t[1],3)
        self.assertEqual(summarize(m+4.01,[6,4,2],7)['dem_win_probability'],1)

    def test_conditions_do_not_force_impossible_outcomes(self):
        m=np.array([[1.,-1.]]*600)
        filtered,status=condition(m,{0:'R'})
        self.assertIsNone(filtered);self.assertEqual(status['retained_draws'],0)
        filtered,status=condition(m,{0:'D',1:'R'})
        self.assertEqual(len(filtered),600)

    def test_minimal_paths_and_joint_frequency(self):
        m=np.array([[1,-1],[1,1],[-1,1],[-1,-1]],float)
        p=paths(m,['A','B'],[2,2],2,party='D')
        self.assertEqual({tuple(x['units']) for x in p['paths']},{('A',),('B',)})
        self.assertTrue(all(x['joint_event_probability']==.25 for x in p['paths']))

    def test_turnout_accounting_and_feasible_threshold(self):
        cells=[{'name':'A','population':100,'turnout':.6,'dem_support':.8},
               {'name':'B','population':100,'turnout':.8,'dem_support':.3}]
        r=turnout_share(cells)
        self.assertAlmostEqual(r['dem_two_party_share'],72/140)
        self.assertAlmostEqual(r['group_thresholds'][0]['turnout_tie_threshold'],32/60)
        with self.assertRaises(ValueError):turnout_share([dict(cells[0],turnout=1.1)])
        with self.assertRaises(ValueError):turnout_share([])

    def test_current_allocation(self):
        self.assertEqual(sum(EV.values()),538)
        self.assertEqual(party_group('Working Families (Democratic Party Candidate)'),'D')
        self.assertEqual(party_group('D-NPL'),'D')
        self.assertEqual(party_group('DNL'),'D')

class ModelTests(unittest.TestCase):
    def setUp(self):
        self.rows=pd.DataFrame([{'year':y,'state':s,'unit':s,'previous_share':.5,'two_party_share':.5,'district':0,'office':'president','contested':True}
                                for y in [2000,2004,2008,2012] for s in ['AA','BB','CC','DD','EE','FF','GG','HH']])

    def test_shared_future_uncertainty(self):
        model=BayesianModel.fit(self.rows,'president')
        future=self.rows[self.rows.year==2012].copy();future['year']=2016
        draw=model.draw(future,2000)
        self.assertGreater(np.corrcoef(draw[:,0],draw[:,1])[0,1],.3)
        self.assertTrue(np.all(np.abs(draw)<=100))
        with self.assertRaises(ValueError):model.draw(self.rows,1000)

    def test_house_map_transition_is_excluded(self):
        rows=pd.DataFrame([{'year':y,'state':'AA','unit':'AA-01','two_party_share':.6,'district':1,'office':'house','contested':True} for y in [2008,2010,2012,2014]])
        self.assertNotIn(2012,feature_rows(rows,'house').year.tolist())

    def test_poll_cutoff_and_dedup(self):
        rng=np.random.default_rng(9);m=rng.normal(0,10,(1000,1))
        report={'office':'president','year':2028,'units':['AA']}
        p=pd.DataFrame([{'poll_id':'a','office':'president','election_year':2028,'unit':'AA','pollster':'X','field_end':'2028-10-01','published_at':'2028-10-02','sample_size':1000,'dem_share':.55,'rep_share':.40,'source_url':'https://example.org'}])
        same,meta=update(m,report,p,'2028-09-01')
        self.assertEqual(meta['used_polls'],0);self.assertTrue(np.array_equal(m,same))
        result,meta=update(m,report,p,'2028-10-03')
        self.assertGreater(np.median(result),0);self.assertEqual(meta['used_polls'],1)
        with self.assertRaises(ValueError):update(m,report,pd.concat([p,p]),'2028-10-03')

if __name__=='__main__':unittest.main()
