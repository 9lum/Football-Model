"""Free nflverse designed-run data for interactive, independently filterable run-gap charts."""
import argparse,datetime as dt,hashlib,io,json,math
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
import pandas as pd
UTC=dt.timezone.utc
SOURCE='https://github.com/nflverse/nflverse-data/releases/download/pbp/'
COLUMNS=['game_id','play_id','season','season_type','week','posteam','defteam','rush_attempt','play_type','no_play','penalty','qb_scramble','qb_kneel','two_point_attempt','run_location','run_gap','yards_gained','epa','rusher_player_id','rusher_player_name','down','qtr','ydstogo','yardline_100','rush_touchdown','fumble_lost']
FIELDS=['gameId','offense','defense','playerId','lane','yards','epa','down','quarter','yardsToGo','yardline','touchdown','fumbleLost']
ALIASES={'LA':'LAR','WSH':'WAS','JAC':'JAX','OAK':'LV','SD':'LAC','STL':'LAR'}
LANES=['left_end','left_tackle','left_guard','middle','right_guard','right_tackle','right_end']
def team(v):return ALIASES.get(str(v),str(v))
def number(v):
 try:return float(v) if pd.notna(v) and math.isfinite(float(v)) else None
 except (ValueError,TypeError):return None

def transform(pbp,schedules,season,now=None):
 now=pd.Timestamp(now or dt.datetime.now(UTC));games={}
 for g in schedules.to_dict('records'):
  if int(g.get('season',0))!=season or pd.isna(g.get('home_score')) or pd.isna(g.get('away_score')):continue
  try:stamp=pd.Timestamp(str(g['gameday'])+' '+str(g.get('gametime') or '13:00')).tz_localize('America/New_York').tz_convert('UTC')
  except (ValueError,TypeError):continue
  if stamp>=now:continue
  games[g['game_id']]={'gameId':g['game_id'],'week':int(g['week']),'kickoff':stamp.isoformat(),'homeTeam':team(g['home_team']),'awayTeam':team(g['away_team']),'seasonType':'REG' if g.get('game_type')=='REG' else 'POST'}
 d=pbp[pbp.game_id.isin(games)&pbp.rush_attempt.eq(1)].copy()
 if 'play_type' in d:d=d[~d.play_type.eq('no_play')]
 for key in ['no_play','penalty','qb_scramble','qb_kneel','two_point_attempt']:
  if key in d:d=d[~d[key].eq(1)]
 if d.duplicated(['game_id','play_id']).any():raise ValueError('Duplicate play identities in run-gap source')
 rows=[];players={};unknown=0
 for r in d.to_dict('records'):
  if pd.isna(r.get('posteam')) or pd.isna(r.get('defteam')):continue
  side=r.get('run_location');gap=r.get('run_gap');lane='middle' if side=='middle' else str(side)+'_'+str(gap)
  if lane not in LANES:lane=None;unknown+=1
  pid=None if pd.isna(r.get('rusher_player_id')) else str(r['rusher_player_id'])
  if pid:players[pid]={'playerId':pid,'name':str(r.get('rusher_player_name') or pid)}
  rows.append([r['game_id'],team(r['posteam']),team(r['defteam']),pid,lane,*[number(r.get(k)) for k in ['yards_gained','epa','down','qtr','ydstogo','yardline_100','rush_touchdown','fumble_lost']]])
 return {'schemaVersion':1,'season':season,'generatedAt':now.isoformat(),'source':SOURCE+'play_by_play_'+str(season)+'.parquet','fields':FIELDS,'games':list(games.values()),'players':players,'plays':rows,'audit':{'eligibleDesignedRuns':len(rows),'locatedRuns':len(rows)-unknown,'unknownLaneRuns':unknown,'completedGames':len(games)},'methodology':'Completed-game designed rushing attempts only. Scrambles, kneels, penalties, nullified plays and two-point attempts excluded. Seven lanes are recorded NFL play-by-play locations, not charted blocking schemes or tracking paths. Unknown lanes remain unknown. EPA success means EPA > 0; explosive means 10+ yards; stuffed means zero or negative yards. Corrected public outcomes are not archived pregame vintages.'}

def download(url):
 with urlopen(Request(url,headers={'User-Agent':'ProjectionsNShit-RunGap/1.0','Cache-Control':'no-cache'}),timeout=90) as response:return response.read(),response.headers.get('Last-Modified')

def run(output=Path('data/run-gaps'),seasons=None,force=False):
 now=dt.datetime.now(UTC);current=now.year if now.month>=3 else now.year-1;seasons=seasons or [current-2,current-1,current];output.mkdir(parents=True,exist_ok=True)
 raw,_=download('https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv');schedule=pd.read_csv(io.BytesIO(raw),low_memory=False);index=[]
 for season in seasons:
  target=output/(str(season)+'.json')
  if season<current and target.exists() and not force:
   prior=json.loads(target.read_text());index.append({'season':season,'maxWeek':max((g['week'] for g in prior['games']),default=0)});continue
  try:raw,modified=download(SOURCE+f'play_by_play_{season}.parquet')
  except HTTPError as e:
   if e.code==404 and season==current:
    print(f'Public play-by-play for {season} is not available yet; retaining published seasons.',flush=True);continue
   raise
  import pyarrow.parquet as pq
  parquet=pq.ParquetFile(io.BytesIO(raw));available=set(parquet.schema_arrow.names)
  required={'game_id','play_id','rush_attempt','posteam','defteam','run_location','run_gap','yards_gained','epa','qb_scramble','qb_kneel','penalty','two_point_attempt','play_type','rush_touchdown'}
  if required-available:raise ValueError('Missing required fields: '+str(sorted(required-available)))
  table=parquet.read(columns=[c for c in COLUMNS if c in available]);payload=transform(table.to_pandas(),schedule,season,now);payload['sourceModifiedAt']=modified;payload['sourceSha256']=hashlib.sha256(raw).hexdigest()
  temp=target.with_suffix('.tmp');temp.write_text(json.dumps(payload,separators=(',',':'),allow_nan=False));temp.replace(target)
  index.append({'season':season,'maxWeek':max((g['week'] for g in payload['games']),default=0)})
  print(json.dumps({'season':season,**payload['audit'],'bytes':target.stat().st_size}),flush=True)
 indexed={v['season']:v for v in index}
 for file in output.glob('[0-9][0-9][0-9][0-9].json'):
  year=int(file.stem)
  if year not in indexed:
   prior=json.loads(file.read_text());indexed[year]={'season':year,'maxWeek':max((g['week'] for g in prior['games']),default=0)}
 index=list(indexed.values())
 (output/'index.json').write_text(json.dumps({'generatedAt':now.isoformat(),'seasons':sorted(index,key=lambda r:r['season'],reverse=True),'source':SOURCE,'freeOnly':True},separators=(',',':')))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('data/run-gaps'));p.add_argument('--seasons');p.add_argument('--force',action='store_true');a=p.parse_args();run(a.output,[int(v) for v in a.seasons.split(',')] if a.seasons else None,a.force)
