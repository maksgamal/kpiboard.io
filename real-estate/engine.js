/* Original KPI Board demo calculation engine. No customer or market data. */
(function(root){
const DAY=86400000, start='2025-01-01', end='2026-12-31';
const epoch=d=>Date.parse(d+'T00:00:00Z'),date=n=>new Date(n).toISOString().slice(0,10),shift=(d,n)=>date(epoch(d)+DAY*n),days=(a,b)=>Math.round((epoch(b)-epoch(a))/DAY),inPeriod=(d,a,b)=>d&&d>=a&&d<=b;
let seed=4291;const random=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296),int=(a,b)=>Math.floor(a+random()*(b-a+1)),pick=a=>a[int(0,a.length-1)],round=v=>Math.round(v*100)/100;
const markets=[
{market:'Spain',country:'ES',currency:'EUR',fx:1.09,cities:['Marbella','Valencia','Barcelona'],portal:['idealista','Fotocasa','Direct / referral'],agents:['Lucía M.','Álvaro R.','Sofia V.']},
{market:'Italy',country:'IT',currency:'EUR',fx:1.09,cities:['Como','Milan','Florence'],portal:['Immobiliare.it','idealista','Direct / referral'],agents:['Giulia B.','Marco F.','Elena C.']},
{market:'Switzerland',country:'CH',currency:'CHF',fx:1.12,cities:['Geneva','Zurich','Lugano'],portal:['Homegate','ImmoScout24','Direct / referral'],agents:['Nina S.','Luca P.','Marc D.']},
{market:'United States',country:'US',currency:'USD',fx:1,cities:['Miami','Austin','San Diego'],portal:['Zillow','MLS / IDX','Direct / referral'],agents:['Alex T.','Jordan W.','Taylor K.']}
];
const properties=[],leads=[],portal=[],deals=[],budget=[],nights=[];
const stageWeight={New:.02,Contacted:.08,Qualified:.18,Viewing:.32,Offer:.55,Contract:.85,Closed:1,Lost:0};
const nDays=days(start,end)+1;
const base=(m,agent,city,type,direction,property)=>({market:m.market,agent,city,type,direction,property});
function generate(){
 for(let i=0;i<900;i++){
  const m=markets[i%4],agent=pick(m.agents),city=pick(m.cities),type=pick(['Apartment','Villa','Townhouse','Commercial']),direction=random()<.78?'Sale':'Long-term rental',id='RE-'+String(i+1).padStart(4,'0'),created=shift(start,int(0,nDays-1)),sqm=int(55,type==='Villa'?370:180);
  const priceLocal=Math.round((direction==='Sale'?(m.market==='Switzerland'?9400: m.market==='United States'?5100:3900)*sqm*(.65+random()*.9):sqm*11*(.6+random()*1.8))/100)*100;
  const ask=round(priceLocal*m.fx),dom=int(22,195),exit=shift(created,dom),outcome=random()<.64?'Closed':random()<.42?'Withdrawn':'Open';
  const closing=outcome==='Closed'?exit:null,withdrawal=outcome==='Withdrawn'?exit:null,activeUntil=closing||withdrawal||shift(end,300);
  const actual=round(ask*(.88+random()*.15)),dim=base(m,agent,city,type,direction,id);
  const p={...dim,created,closing,withdrawal,ask,priceLocal,currency:m.currency,sqm,exclusive:random()<.62,actual,activeUntil};
  properties.push(p);
  let n=int(5,15),winIndex=outcome==='Closed'?int(0,n-1):-1;
  for(let j=0;j<n;j++){
   const win=j===winIndex, maxLead=Math.max(0,Math.min(days(created,activeUntil)-1,days(created,end))), lag=win?Math.max(0,Math.min(dom-18,maxLead)):int(0,maxLead),ld=shift(created,lag),source=pick(m.portal),respond=random()<.89||win,qual=respond&&(random()<.68||win),view=qual&&(random()<.72||win),offer=view&&(random()<.34||win),contract=offer&&(random()<.30||win),rmin=respond?int(3,180):null;
   const contact=respond?shift(ld, rmin>120?1:0):null,qualDate=qual?shift(ld,win?2:int(1,6)):null,viewDate=view?shift(qualDate,win?3:int(2,12)):null,offerDate=offer?shift(viewDate,win?3:int(1,10)):null,contractDate=contract?shift(offerDate,win?3:int(2,15)):null;
   const closeDate=win?closing:null, candidateLost=!win&&random()<.7?shift(ld,int(16,120)):null, lostDate=!win&&(closing||withdrawal)?[candidateLost,closing||withdrawal].filter(Boolean).sort()[0]:candidateLost;
   const actualGci=win?round(actual*(direction==='Sale'?(.015+random()*.025):(.45+random()*.5))):0, split=round(actualGci*(.37+random()*.22)),referral=source==='Direct / referral'?round(actualGci*.08):0,bonus=win&&random()<.22?round(actualGci*.04):0,payDate=win?shift(closeDate,int(2,45)):null;
   const lead={...dim,source,id:'L-'+i+'-'+j,day:ld,contact,qualDate,viewDate,offerDate,contractDate,closeDate,lostDate,responseMinutes:rmin,ask,actual,actualGci,split,referral,bonus,payDate,sqm,currency:m.currency,originalPrice:round(actual/m.fx)};
   leads.push(lead);
   if(win)deals.push(lead);
   // Portal activity fact, correlated with generated lead without joining raw deals to all impressions.
   const spend=source==='Direct / referral'?0:round(int(10,65)*m.fx);
   portal.push({...dim,source,id:'P-'+i+'-'+j+'-1',day:ld,views:int(32,440),saves:int(0,18),contacts:1,spend});
   portal.push({...dim,source,id:'P-'+i+'-'+j+'-2',day:shift(ld,-int(0,Math.min(6,days(created,ld)))),views:int(20,220),saves:int(0,12),contacts:0,spend:source==='Direct / referral'?0:round(int(0,24)*m.fx)});
  }
 }
 for(const m of markets)for(const agent of m.agents)for(let d=0;d<nDays;d++){
  const day=shift(start,d),dow=new Date(epoch(day)).getUTCDay(),work=dow!==0&&dow!==6;
  budget.push({market:m.market,agent,day,planGci:work?round(1120*m.fx):0,overhead:round((work?72:22)*m.fx),planExpense:round((work?210:65)*m.fx)});
 }
 for(let i=0;i<32;i++){
  const m=markets[i%4],city=pick(m.cities),agent=pick(m.agents),type=pick(['Apartment','Villa']),property='STR-'+String(i+1).padStart(3,'0');
  for(let d=0;d<nDays;d++){
   const day=shift(start,d),month=Number(day.slice(5,7)),peak=m.market==='Switzerland'?[12,1,2,7,8].includes(month):[6,7,8,9].includes(month),available=random()>.10,booked=available&&random()<(peak?.82:.43),source=booked?pick(['Airbnb','Booking.com','VRBO','Direct booking']):'Unbooked',revenue=booked?round((type==='Villa'?230:98)*(peak?1.5:1)*m.fx*(.8+random()*.5)):0;
   nights.push({...base(m,agent,city,type,'Vacation rental',property),source,day,available:+available,booked:+booked,revenue,channelFee:round(revenue*(source==='Direct booking'?.04:.13)),ownerNet:round(revenue*.71)});
  }
 }
}
generate();
const metrics={
 leads:['CRM leads','count','Lead-created date; one distinct synthetic CRM inquiry.'],
 contacted:['Contacted leads','count','Created in period and contacted by period end.'],
 qualified:['Qualified leads','count','Created in period and qualified by period end.'],
 viewings:['Leads with viewing','count','Created in period, at least one viewing by period end; not appointment count.'],
 offers:['Leads with offer','count','Created in period, offer by period end.'],
 contracts:['Leads under contract','count','Created in period, reached contract by period end.'],
 cohortClosed:['Cohort closings','count','Lead-created cohort closing by period end; not all closings in period.'],
 cohortConversion:['Lead → closed','rate','Cohort closings / leads; recent cohorts have less time to mature.'],
 response:['Avg response','minutes','Sum of first response minutes / contacted leads.'],
 fast:['Response ≤ 15 min','rate','Contacted within 15 minutes / leads contacted in the cohort.'],
 listings:['Active listings','count','Distinct listing inventory at period end, never sum across dates.'],
 newListings:['New listings','count','Listing-created date in period.'],
 aged:['Active > 90 days','count','Still-active listings with days on market > 90 at period end.'],
 dom:['Avg active DOM','days','Days of active inventory at end / active listings.'],
 exclusive:['Exclusive share','rate','Exclusive active listings / active inventory.'],
 activeAsk:['Active ask value','money','Sum of asking price at period end (synthetic USD equivalent).'],
 views:['Listing views','count','Portal detail views, not unique people.'],
 saves:['Favorites','count','Synthetic portal favorites.'],
 contacts:['Portal enquiries','count','Provider event count; not deduplicated people across portals.'],
 contactRate:['Enquiries / views','rate','Portal enquiries divided by portal detail views.'],
 spend:['Marketing spend','money','Cost of portal / campaign events in period.'],
 cpl:['Cost / enquiry','money','Marketing spend divided by portal enquiries.'],
 cohortGci:['Cohort GCI realized','money','Commission on closes by period end attributed to leads created within period; not same as period-close GCI.'],
 roi:['Cohort GCI / spend','multiple','Cohort commission / tracked portal spend. This is not net ROI or causal attribution.'],
 closed:['Closed deals','count','Distinct closed transactions by closing date in selected period.'],
 volume:['Sale / lease value','money','Deal value in USD-equivalent; sale and monthly rent are different units, do not mix.'],
 gci:['Gross commission (GCI)','money','Gross commissions on deals closed in period.'],
 avgGci:['GCI / closing','money','GCI divided by number of closed deals.'],
 split:['Agent payout','money','Agent share of closed commission before bonus.'],
 bonus:['Agent bonuses','money','Illustrative bonuses earned on closed deals.'],
 referral:['Referral fees','money','External referral cost of closed deals.'],
 net:['Brokerage commission','money','GCI - splits - referral - bonus, before marketing and overhead.'],
 paid:['Paid GCI','money','GCI on deals closed in period with payment by period end.'],
 unpaid:['Unpaid cohort GCI','money','GCI on period-closed deals not paid by period end; not total balance sheet receivable.'],
 closedDOM:['Avg closed DOM','days','Listing-create to close elapsed days / closed deals.'],
 saleRatio:['Close / ask','rate','Combined close prices / original asking prices, same contract direction only.'],
 priceM2:['Price / m²','money','Sum sale or monthly-rent value / sum area, not median market price.'],
 pipeline:['Open opportunities','count','Qualified, viewing, offer or contract opportunities at end; distinct prospects, may refer to the same property.'],
 potential:['Pipeline value','money','Illustrative commission opportunity based on ask × assumed fee; not booked revenue.'],
 weighted:['Weighted GCI forecast','money','Potential GCI × illustrative stage probability, not a guarantee.'],
 stale:['Stale opportunities','count','Open opportunities with last recorded stage > 30 days before period end.'],
 planGci:['GCI target','money','Synthetic daily planned GCI, summed for exact period.'],
 overhead:['Operating costs','money','Synthetic expense allocations; not audited financials.'],
 planExpense:['Cost budget','money','Synthetic daily non-commission cost target.'],
 profit:['Contribution','money','Brokerage commission minus marketing and operating costs; before tax.'],
 profitMargin:['Contribution margin','rate','Contribution / gross commission.'],
 gciVsPlan:['GCI vs target','rate','Actual GCI / synthetic target.'],
 costVar:['Budget less costs','money','Cost budget − marketing − operating costs. Positive favorable.'],
 available:['Bookable nights','count','Property-night days available to guests (excluding blocked nights).'],
 booked:['Booked nights','count','Booked eligible property-nights in selected stay period.'],
 occupancy:['Occupancy','rate','Booked nights / bookable nights.'],
 rentalRevenue:['Night revenue','money','Gross synthetic stay revenue, not payment date.'],
 adr:['ADR','money','Gross night revenue / booked nights.'],
 revpan:['RevPAN','money','Gross night revenue / bookable nights.'],
 channelFee:['Channel fees','money','Modeled fees on booked nights.'],
 ownerNet:['Owner proceeds (model)','money','Illustrative 71% of night revenue; not settlement or income statement.']
};
const common=['market','agent','city','type','direction','property'];
const reports=[
 {id:'executive',title:'Executive overview',group:'Business',note:'Revenue, lead flow and marketing costs in one place. Separate close-date and lead-created measures; no market claims.',keys:['gci','net','profit','closed','leads','spend','cohortConversion','avgGci'],primary:'gci',dims:['market','agent'],chart:'market'},
 {id:'inventory',title:'Listing portfolio',group:'Sales',note:'Inventory as of the last day: active, aging, asking value and exclusivity. New listings use their actual listing-created date.',keys:['listings','newListings','aged','dom','exclusive','activeAsk'],primary:'listings',dims:common,chart:'city',stock:true},
 {id:'funnel',title:'Lead conversion & SLA',group:'Sales',note:'Same lead-created cohort measured by period end. Response speed and mature outcomes; short windows are not comparable to fully mature cohorts.',keys:['leads','contacted','qualified','viewings','offers','contracts','cohortClosed','cohortConversion','response','fast'],primary:'qualified',dims:[...common,'source'],chart:'source',funnel:true},
 {id:'marketing',title:'Portal & marketing ROI',group:'Growth',note:'Portal views, favorites, enquiries, costs and cohort GCI. Lead source attribution is modeled, not guaranteed. No marketplace access claimed.',keys:['views','saves','contacts','contactRate','spend','cpl','cohortGci','roi'],primary:'contacts',dims:[...common,'source'],chart:'source'},
 {id:'agents',title:'Agent scorecard',group:'Business',note:'Individual activity and close-date output; cohort conversion, first response, gross earnings and earned bonuses.',keys:['closed','gci','avgGci','split','bonus','leads','cohortConversion','response'],primary:'gci',dims:['market','agent','city','type','direction','source','property'],chart:'agent'},
 {id:'pipeline',title:'Deal pipeline & forecast',group:'Sales',note:'Open qualified opportunities at end of period; multiple prospects can pursue the same property. Stage weights are illustrative and configurable in source.',keys:['pipeline','potential','weighted','stale'],primary:'weighted',dims:[...common,'source','stage'],chart:'stage',stock:true},
 {id:'commission',title:'Commission & payouts',group:'Finance',note:'Closing-date gross commission, agent splits, bonuses, referral costs and payment status at period end.',keys:['gci','split','referral','bonus','net','paid','unpaid','closed','avgGci'],primary:'net',dims:[...common,'source'],chart:'agent'},
 {id:'finance',title:'Brokerage P&L & plan',group:'Finance',note:'Illustrative contribution P&L. Revenue is commission, not property transaction value. Costs/targets are allocated only by agent and market.',keys:['gci','planGci','gciVsPlan','net','spend','overhead','planExpense','costVar','profit','profitMargin'],primary:'profit',dims:['market','agent'],chart:'market'},
 {id:'pricing',title:'Local markets & pricing',group:'Sales',note:'Agency’s own closed portfolio only, not all properties in a city. Sale and monthly long-term rent are separated. Currency conversion uses synthetic fixed rates.',keys:['volume','closed','priceM2','saleRatio','closedDOM','avgGci'],primary:'volume',dims:common,chart:'city',direction:true},
 {id:'rentals',title:'Vacation rental performance',group:'Rentals',note:'Property-night grain across holiday homes. Bookable nights exclude owner/maintenance blocks. Channel revenue, occupancy, ADR, RevPAN and owner model.',keys:['available','booked','occupancy','rentalRevenue','adr','revpan','channelFee','ownerNet'],primary:'rentalRevenue',dims:[...common,'source'],chart:'source'}
];
const dimLabel={market:'Country',agent:'Agent',city:'Office / city',type:'Property type',direction:'Business line',property:'Property ID',source:'Source / portal',stage:'Stage',day:'Date'};
const alias={executive:['leads','deals','portal','budget'],inventory:['properties'],funnel:['leads'],marketing:['portal','leads'],agents:['leads','deals'],pipeline:['leads'],commission:['deals'],finance:['deals','portal','budget'],pricing:['deals'],rentals:['nights']};
const data={properties,leads,portal,deals,budget,nights};
function stage(l,e){if(l.closeDate&&l.closeDate<=e)return 'Closed';if(l.lostDate&&l.lostDate<=e)return 'Lost';if(l.contractDate&&l.contractDate<=e)return 'Contract';if(l.offerDate&&l.offerDate<=e)return 'Offer';if(l.viewDate&&l.viewDate<=e)return 'Viewing';if(l.qualDate&&l.qualDate<=e)return 'Qualified';if(l.contact&&l.contact<=e)return 'Contacted';return 'New'}
const dimsFor=(r,k)=>r[k]??'Unassigned';
const propertiesById=new Map(properties.map(p=>[p.property,p]));
function match(r,f){return Object.entries(f).every(([k,v])=>v==='All'||k==='stage'||dimsFor(r,k)===v)}
function collect(report,a,b,filters={}){
 const result=[];if(report.direction&&(!filters.direction||filters.direction==='All'))filters={...filters,direction:'Sale'};
 const put=(r,day,kind,fields)=>result.push({...Object.fromEntries(report.dims.map(d=>[d,dimsFor(r,d)])),day,kind,recordId:r.id||[r.property||r.agent,day,kind].join(':'),...fields});
 for(const kind of alias[report.id])for(const r of data[kind]){
  if(!match(r,filters))continue;
  if(kind==='properties'){
   const isActive=r.created<=b&&(!r.closing||r.closing>b)&&(!r.withdrawal||r.withdrawal>b);
   if(isActive)put(r,b,'Active listing',{listings:1,aged:+(days(r.created,b)>90),domDays:days(r.created,b),exclusiveCount:+r.exclusive,activeAsk:r.ask});
   if(inPeriod(r.created,a,b))put(r,r.created,'New listing',{newListings:1});
  }else if(kind==='leads'){
   if(report.id==='pipeline'){
    if(r.day>b)continue;const s=stage(r,b);if(!['Qualified','Viewing','Offer','Contract'].includes(s))continue;
    if(filters.stage&&filters.stage!=='All'&&s!==filters.stage)continue;
    const last=[r.day,r.contact,r.qualDate,r.viewDate,r.offerDate,r.contractDate].filter(d=>d&&d<=b).sort().at(-1);
    const potential=round(r.ask*(r.direction==='Sale'?.026:.65));
    put({...r,stage:s},b,'Open opportunity',{pipeline:1,potential,weighted:round(potential*stageWeight[s]),stale:+(days(last,b)>30)});
   }else if(inPeriod(r.day,a,b)){
    const reached=d=>+(!!d&&d<=b&&(!r.lostDate||d<=r.lostDate));
    const contacted=reached(r.contact),closed=reached(r.closeDate);
    put(r,r.day,'Lead cohort',{leads:1,contacted,qualified:reached(r.qualDate),viewings:reached(r.viewDate),offers:reached(r.offerDate),contracts:reached(r.contractDate),cohortClosed:closed,responseSum:contacted?r.responseMinutes:0,fastCount:contacted&&r.responseMinutes<=15?1:0,cohortGci:closed?r.actualGci:0});
   }
  }else if(kind==='deals'){
   if(!inPeriod(r.closeDate,a,b))continue;
   put(r,r.closeDate,'Closed transaction',{closed:1,volume:r.actual,askClosed:r.ask,gci:r.actualGci,split:r.split,bonus:r.bonus,referral:r.referral,paid:r.payDate<=b?r.actualGci:0,unpaid:r.payDate>b?r.actualGci:0,closedDomDays:days(propertiesById.get(r.property).created,r.closeDate),sqm:r.sqm});
  }else if(kind==='portal'&&inPeriod(r.day,a,b)){
   put(r,r.day,'Portal activity',{views:r.views,saves:r.saves,contacts:r.contacts,spend:r.spend});
  }else if(kind==='budget'&&inPeriod(r.day,a,b)){
   put(r,r.day,'Operating cost / plan',{planGci:r.planGci,overhead:r.overhead,planExpense:r.planExpense});
  }else if(kind==='nights'&&inPeriod(r.day,a,b)){
   put(r,r.day,'Property night',{available:r.available,booked:r.booked,rentalRevenue:r.revenue,channelFee:r.channelFee,ownerNet:r.ownerNet});
  }
 }
 return result;
}
const sum=(rows,k)=>rows.reduce((s,r)=>s+(r[k]??0),0),ratio=(a,b)=>b?a/b:null;
function calc(rows,k){
 const s=k=>sum(rows,k); if(!rows.length)return null;
 switch(k){
 case'net':return s('gci')-s('split')-s('referral')-s('bonus');
 case'profit':return calc(rows,'net')-s('spend')-s('overhead');
 case'profitMargin':return ratio(calc(rows,'profit'),s('gci'));
 case'gciVsPlan':return ratio(s('gci'),s('planGci'));
 case'costVar':return s('planExpense')-s('spend')-s('overhead');
 case'avgGci':return ratio(s('gci'),s('closed'));
 case'cohortConversion':return ratio(s('cohortClosed'),s('leads'));
 case'response':return ratio(s('responseSum'),s('contacted'));
 case'fast':return ratio(s('fastCount'),s('contacted'));
 case'dom':return ratio(s('domDays'),s('listings'));
 case'exclusive':return ratio(s('exclusiveCount'),s('listings'));
 case'contactRate':return ratio(s('contacts'),s('views'));
 case'cpl':return ratio(s('spend'),s('contacts'));
 case'roi':return ratio(s('cohortGci'),s('spend'));
 case'closedDOM':return ratio(s('closedDomDays'),s('closed'));
 case'saleRatio':return ratio(s('volume'),s('askClosed'));
 case'priceM2':return ratio(s('volume'),s('sqm'));
 case'occupancy':return ratio(s('booked'),s('available'));
 case'adr':return ratio(s('rentalRevenue'),s('booked'));
 case'revpan':return ratio(s('rentalRevenue'),s('available'));
 default:return s(k)
 }
}
function options(report,d){if(d==='stage')return ['Qualified','Viewing','Offer','Contract'];if(report.direction&&d==='direction')return ['Sale','Long-term rental'];return [...new Set(alias[report.id].flatMap(k=>data[k].map(r=>r[d]).filter(Boolean)))].sort()}
function group(rows,d){const out=new Map;for(const r of rows){const key=dimsFor(r,d);if(!out.has(key))out.set(key,[]);out.get(key).push(r)}return out}
const format=(v,k)=>{if(v==null||!Number.isFinite(v))return '—';let type=metrics[k]?.[1]||'count';if(type==='rate')return (100*v).toLocaleString('en-US',{maximumFractionDigits:1})+'%';if(type==='multiple')return v.toFixed(2)+'×';if(type==='money')return v.toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:['cpl','adr','revpan','priceM2'].includes(k)?2:0});return v.toLocaleString('en-US',{maximumFractionDigits:type==='count'?0:1})+(type==='minutes'?' min':type==='days'?' d':'')};
const api={start,end,markets,properties,leads,deals,portal,budget,nights,metrics,reports,dimLabel,stage,format,calc,collect,group,options,shift,days,inPeriod};
if(typeof module!=='undefined')module.exports=api;else root.RE=api;
})(typeof window!=='undefined'?window:globalThis);
