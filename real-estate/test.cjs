const assert=require('node:assert/strict'),e=require('./engine.js');
const a='2026-01-01',b='2026-12-31',r=id=>e.reports.find(r=>r.id===id),v=(id,k,f={})=>e.calc(e.collect(r(id),a,b,f),k),close=(a,b)=>assert.ok(Math.abs(a-b)<1e-5*Math.max(1,Math.abs(a),Math.abs(b)),a+' != '+b);
let checks=0;const ok=x=>{assert.ok(x);checks++};
ok(new Set(e.properties.map(x=>x.property)).size===e.properties.length);ok(new Set(e.leads.map(x=>x.id)).size===e.leads.length);ok(new Set(e.deals.map(x=>x.property)).size===e.deals.length);
ok(e.deals.every(d=>d.closeDate>d.day&&d.payDate>=d.closeDate&&d.actualGci>=d.split+d.referral+d.bonus));
ok(e.nights.every(x=>x.booked<=x.available&&x.ownerNet<=x.revenue&&x.channelFee<=x.revenue));
ok(e.leads.every(x=>!x.contractDate||x.contractDate>=x.offerDate));ok(e.leads.every(x=>!x.offerDate||x.offerDate>=x.viewDate));
for(const c of e.reports){
  for(const period of [['2026-12-02','2026-12-31'],[a,b],[e.start,e.end]])for(const f of [{},{market:'Spain'},{market:'Switzerland'},{market:'United States'},{market:'Italy'}]){
    const rows=e.collect(c,...period,f);
    for(const k of c.keys){
      const x=e.calc(rows,k);ok(x===null||Number.isFinite(x));if(e.metrics[k][1]==='rate'&&['occupancy','contactRate','cohortConversion','exclusive','fast'].includes(k))ok(x===null||(x>=0&&x<=1));
    }
  }
}
close(v('executive','gci'),v('commission','gci'));checks++;
close(v('executive','profit'),v('finance','profit'));checks++;
close(v('agents','gci'),v('commission','gci'));checks++;
close(v('commission','gci'),v('commission','paid')+v('commission','unpaid'));checks++;
close(v('commission','gci'),v('commission','split')+v('commission','bonus')+v('commission','referral')+v('commission','net'));checks++;
close(v('finance','profit'),v('finance','net')-v('finance','spend')-v('finance','overhead'));checks++;
close(v('marketing','contactRate'),v('marketing','contacts')/v('marketing','views'));checks++;
close(v('marketing','contacts'),v('funnel','leads'));checks++;
close(v('funnel','cohortConversion'),v('funnel','cohortClosed')/v('funnel','leads'));checks++;
const funnel=['leads','contacted','qualified','viewings','offers','contracts','cohortClosed'].map(k=>v('funnel',k));ok(funnel.every((n,i)=>i===0||n<=funnel[i-1]));
close(v('rentals','occupancy'),v('rentals','booked')/v('rentals','available'));checks++;
close(v('rentals','revpan'),v('rentals','adr')*v('rentals','occupancy'));checks++;
close(v('inventory','listings'),e.properties.filter(p=>p.created<=b&&(!p.closing||p.closing>b)&&(!p.withdrawal||p.withdrawal>b)).length);checks++;
ok(e.collect(r('pipeline'),a,b,{stage:'Offer'}).every(x=>x.stage==='Offer'));ok(e.collect(r('pipeline'),a,b,{}).every(x=>['Qualified','Viewing','Offer','Contract'].includes(x.stage)));
const expected=e.deals.filter(d=>d.closeDate>=a&&d.closeDate<=b&&d.direction==='Sale').reduce((s,d)=>s+d.actual,0);close(v('pricing','volume'),expected);checks++;
ok(e.collect(r('pricing'),a,b,{direction:'Long-term rental'}).every(x=>x.direction==='Long-term rental'));
for(const c of e.reports){const rows=e.collect(c,a,b,{market:'Spain'});ok(rows.every(x=>x.market==='Spain')); for(const key of c.keys){const n=e.calc(rows,key);ok(n==null||Number.isFinite(n));}}
console.log(JSON.stringify({checks,reports:e.reports.length,properties:e.properties.length,leads:e.leads.length,deals:e.deals.length,portalEvents:e.portal.length,budgetRows:e.budget.length,propertyNights:e.nights.length,totalDistinctFacts:e.properties.length+e.leads.length+e.portal.length+e.budget.length+e.nights.length,december:Object.fromEntries(e.reports.map(r=>[r.id,e.calc(e.collect(r,'2026-12-02','2026-12-31'),r.primary)]))},null,2));
