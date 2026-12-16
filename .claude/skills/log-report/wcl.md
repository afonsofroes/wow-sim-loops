# Warcraft Logs Forever endpoints

Call these with `fetch()` from a tab already on `https://forever.warcraftlogs.com/reports/<code>`. It shares that tab's session, so the bot check passes. All of them return JSON.

- `R` is the report code, `F` the fight ID, `S`/`E` the fight's start/end timestamps (ms), and `P` the player's actor ID.
- Divide `timestamp - S` by 1000 to get seconds into the fight.

| What | Path (`/reports/...`) |
|---|---|
| Fights and actors | `fights-and-participants/R/0?lang=en&` → `.fights[]` (`id, name, start_time, end_time, kill`), plus the participants |
| Player casts (cast events, with `classResources` per cast) | `casts-events/R/F/S/E/P/0/Any/0/0/Any/0/0/-1.0.-1.-1/0/2` |
| Resource graph | `resources-graph/R/F/S/E/T/0/P/0/-1.0.-1.-1/0/Any` → `.series[0].data` = `[t, value]` |
| Resource change events | `resources-events/R/F/S/E/T/0/P/0/-1.0.-1.-1/0/Any/` → `.events[]` (`type: "resourcechange"`, `resourceChange`, `waste`, `classResources`) |

`T` (resource type): `100` mana %, `1000` health, `1001` attack power, `1002` spell power.

**Table pages** (damage done, casts, auras/buffs, damage taken by target) are page views: `?fight=F&type=damage-done|casts|auras&source=P`, and `&view=targets` or `&view=events`. To read one, load it in the tab and read the text, or capture its data endpoint: load the view, then run

```js
performance.getEntriesByType('resource').map(e => e.name)
  .filter(n => /warcraftlogs\.com\/reports\//.test(n) && !/\.(js|css|png|jpg)/.test(n))
```

Maelstrom Weapon stack events come from the player's buff events (`type=auras&view=events`). Capture their endpoint this way the first time, then add the path to the table above.

## Mana snippet

These were the per-fight mana measures in the first report. Fill in `R`, `P` and the list of fights `F`.

```js
(async()=>{const R='CODE', P=65, F=[[37,'Boss',15639195,15840315]]; const out={};
const B='https://forever.warcraftlogs.com/reports/';
await Promise.all(F.map(async([id,n,s,e])=>{
 const [gr,ev,ce]=await Promise.all([
  fetch(`${B}resources-graph/${R}/${id}/${s}/${e}/100/0/${P}/0/-1.0.-1.-1/0/Any`).then(r=>r.json()),
  fetch(`${B}resources-events/${R}/${id}/${s}/${e}/100/0/${P}/0/-1.0.-1.-1/0/Any/`).then(r=>r.json()),
  fetch(`${B}casts-events/${R}/${id}/${s}/${e}/${P}/0/Any/0/0/Any/0/0/-1.0.-1.-1/0/2`).then(r=>r.json())]);
 const ser=gr.series[0].data, at=t=>{let v=null;for(const[tt,vv]of ser){if(tt<=t)v=vv;else break}return v};
 let b5=0,b10=0,b20=0,min=100;for(let i=0;i<ser.length;i++){const[t,v]=ser[i],d=((i+1<ser.length?ser[i+1][0]:e)-t)/1000;if(v<5)b5+=d;if(v<10)b10+=d;if(v<20)b20+=d;min=Math.min(min,v)}
 const lows=[];let st=null;for(const[t,v]of ser){if(v<10&&st==null)st=t;if(v>=10&&st!=null){lows.push(`${((st-s)/1e3)|0}-${((t-s)/1e3)|0}s`);st=null}}if(st!=null)lows.push(`${((st-s)/1e3)|0}-end`);
 const gains={},pots=[];for(const x of ev.events){if(x.type!='resourcechange'||x.targetID!=P)continue;const nm=x.ability.name;(gains[nm]=gains[nm]||[0,0,0]);gains[nm][0]+=x.resourceChange;gains[nm][1]+=x.waste||0;gains[nm][2]++;if(/Restore Mana|Potion|Rune/i.test(nm))pots.push(`${((x.timestamp-s)/1e3)|0}s +${x.resourceChange} (waste ${x.waste||0})`)}
 const casts=ce.events.filter(x=>x.type=='cast'&&x.sourceID==P);let gaps=0,gapSec=0;for(let i=1;i<casts.length;i++){const d=(casts[i].timestamp-casts[i-1].timestamp)/1000;if(d>2.5&&at(casts[i-1].timestamp)<10){gaps++;gapSec+=d}}
 out[n]={start:ser[0][1],min,secBelow5:b5|0,secBelow10:b10|0,secBelow20:b20|0,lows,pots,idleUnder10:`${gaps} gaps, ${gapSec|0}s`,gains}}));
return JSON.stringify(out)})()
```
