import unittest,pandas as pd
from scripts.refresh_run_gaps import transform
class RunGapDataTests(unittest.TestCase):
 def test_only_completed_valid_designed_runs_enter_chart_and_unknowns_stay_unknown(self):
  schedule=pd.DataFrame([dict(game_id='g',season=2026,week=1,gameday='2026-09-10',gametime='20:15',game_type='REG',home_team='LA',away_team='SEA',home_score=20,away_score=10)])
  base=dict(game_id='g',season=2026,rush_attempt=1,posteam='LA',defteam='SEA',run_location='middle',run_gap=None,rusher_player_id='p',rusher_player_name='Runner',yards_gained=0,epa=-.4,down=1,qtr=1,ydstogo=10,yardline_100=5,rush_touchdown=0,fumble_lost=0)
  rows=[{**base,'play_id':1},{**base,'play_id':2,'run_location':None},{**base,'play_id':3,'qb_scramble':1},{**base,'play_id':4,'penalty':1},{**base,'play_id':5,'qb_kneel':1},{**base,'play_id':6,'two_point_attempt':1},{**base,'play_id':7,'no_play':1},{**base,'play_id':8,'game_id':'future'},{**base,'play_id':9,'play_type':'no_play'}]
  result=transform(pd.DataFrame(rows),schedule,2026,'2026-10-01T00:00Z')
  self.assertEqual(result['audit']['eligibleDesignedRuns'],2);self.assertEqual(result['audit']['unknownLaneRuns'],1);self.assertEqual(result['plays'][0][1],'LAR');self.assertEqual(result['plays'][0][4],'middle');self.assertEqual(result['plays'][0][5],0);self.assertIsNone(result['plays'][1][4])
 def test_duplicate_play_identities_fail_instead_of_inflating_volume(self):
  schedule=pd.DataFrame([dict(game_id='g',season=2026,week=1,gameday='2026-09-10',gametime='20:15',game_type='REG',home_team='LA',away_team='SEA',home_score=20,away_score=10)])
  rows=pd.DataFrame([dict(game_id='g',play_id=1,rush_attempt=1)]*2)
  with self.assertRaises(ValueError):transform(rows,schedule,2026,'2026-10-01T00:00Z')
