export const LANES=['left_end','left_tackle','left_guard','middle','right_guard','right_tackle','right_end'];
export const laneLabel=v=>v.replaceAll('_',' ');
const decoded=new WeakMap();
function decode(data){if(!decoded.has(data))decoded.set(data,data.plays.map(r=>Object.fromEntries(data.fields.map((f,i)=>[f,r[i]]))));return decoded.get(data);}
/** @param {any} data @param {any} [options] */
export function selectRuns(data,{team,playerId,defense=false,sample=0,zone=0,down=0,quarter=0,type='REG',weekFrom=0,weekTo=0,beforeKickoff}={}){
 const games=data.games.filter(g=>(type==='ALL'||g.seasonType===type)&&(!weekFrom||g.week>=Number(weekFrom))&&(!weekTo||g.week<=Number(weekTo))&&(!beforeKickoff||Date.parse(g.kickoff)<Date.parse(beforeKickoff))&&(playerId||g.homeTeam===team||g.awayTeam===team)).sort((a,b)=>Date.parse(b.kickoff)-Date.parse(a.kickoff));
 const ids=new Set(games.map(g=>g.gameId)),rows=decode(data).filter(r=>ids.has(r.gameId)&&(playerId?r.playerId===playerId:r[defense?'defense':'offense']===team));
 // Player samples count games with a recorded designed rush; team samples count completed team games.
 const ordered=playerId?games.filter(g=>rows.some(r=>r.gameId===g.gameId)):games;
 const selected=new Set((sample?ordered.slice(0,Number(sample)):ordered).map(g=>g.gameId));
 return rows.filter(r=>selected.has(r.gameId)&&(!zone||(Number.isFinite(r.yardline)&&r.yardline>0&&r.yardline<=zone))&&(!down||r.down===Number(down))&&(!quarter||(Number(quarter)===5?r.quarter>=5:r.quarter===Number(quarter))));
}
export function summarizeRuns(rows){
 const located=rows.filter(r=>LANES.includes(r.lane));
 const lanes=LANES.map(lane=>{const r=located.filter(v=>v.lane===lane),e=r.filter(v=>Number.isFinite(v.epa)),y=r.filter(v=>Number.isFinite(v.yards));const avg=(a,key)=>a.length?a.reduce((s,v)=>s+v[key],0)/a.length:null;return {lane,carries:r.length,share:located.length?r.length/located.length:0,epa:avg(e,'epa'),totalEPA:e.length?e.reduce((s,v)=>s+v.epa,0):null,ypc:avg(y,'yards'),epaCount:e.length,yardCount:y.length,success:e.length?e.filter(v=>v.epa>0).length/e.length:null,explosive:y.length?y.filter(v=>v.yards>=10).length/y.length:null,stuffed:y.length?y.filter(v=>v.yards<=0).length/y.length:null,touchdowns:r.filter(v=>v.touchdown===1).length};});
 return {lanes,total:rows.length,located:located.length,unknown:rows.length-located.length};
}

export function leagueLanes(data,filters){const teams=[...new Set(data.games.flatMap(g=>[g.homeTeam,g.awayTeam]))];return teams.map(team=>({team,...summarizeRuns(selectRuns(data,{...filters,team,playerId:undefined}))}));}
