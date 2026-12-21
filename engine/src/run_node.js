const fs=require('fs');
const UDI=require('./engine.js');
const raw=JSON.parse(fs.readFileSync(process.argv[2]||'example.json','utf8'));
(async()=>{
let t0=Date.now();
const b=UDI.buildModel(raw); console.log('ok',b.ok, JSON.stringify(b.errors), JSON.stringify(b.warnings), 'fp', b.model&&b.model.fingerprint, Date.now()-t0,'ms');
const M=b.model; t0=Date.now();
const V=UDI.vee(M); console.log('VEE', V.summary, Date.now()-t0,'ms');
for(const c of V.checks) console.log('  ',c.status, c.check, c.scope, c.value);
const B=UDI.baseline(M);
for(const k of ['elec','gas']){const o=B[k]; if(o.error){console.log(k,o.error);continue;} console.log(k,o.label,'beta',o.beta.map(x=>x.toFixed(4)),'p',o.p.map(x=>x.toExponential(2)),'R2',o.R2.toFixed(4),'adj',o.adjR2.toFixed(4),'CV',(100*o.cvrmse).toFixed(2),'NMBE',o.nmbe.toExponential(2),'F',o.F.toFixed(1),'pF',o.pF.toExponential(2),'EnPI',o.report.enpi.toFixed(4), o.note||''); console.log('  gates', o.gates.map(g=>g.pass?'P':'F').join(''));}
t0=Date.now();
const D=await UDI.dispatch(M,V.cleaned,{np1Compare:true});
console.log('dispatch ms',Date.now()-t0);
for(const k of ['ch','cp','bl']){const s=D.systems[k]; console.log(k, s.r.method, 'NS',s.r.NS, 'calib',s.calib&&{cv:(100*s.calib.cvrmse).toFixed(2),bias:(100*s.calib.bias).toFixed(2)}, 'meas',s.tot.meas.toFixed(0),'model',s.tot.model.toFixed(0),'opt',s.tot.opt.toFixed(0),'gap%',(100*s.tot.gapPct).toFixed(1),'gapEGP',s.tot.gapC.toFixed(0),'tCO2',s.tot.gapCO2.toFixed(1),'starts opt',s.r.starts,'act',s.actStarts,'unmet',s.r.unmetHours,'relaxed',s.r.relaxed,'over',s.over, s.r.conv.map(c=>c.id+':'+c.convex).join(','));}
console.log('TOTAL', D.total, 'pressure', D.pressure.savedKWh.toFixed(0), D.pressure.savedC.toFixed(0), 'np1', D.np1);
console.log('top', D.topHours.slice(0,3).map(h=>h.ts+' '+h.gap.toFixed(0)+' '+h.reasons.map(r=>r.text).join(' | ')));
const HV=UDI.hvac(M,D,{exponent:3}); console.log('HVAC', HV.tot, HV.nonProd, HV.starts);
for(const r of HV.rows) console.log('  ',r.z.id, r.gate, r.setKWh.toFixed(0), r.minOpKWh.toFixed(0), r.shadow.toFixed(0));
const RU=UDI.rules(M,V,D,HV); for(const r of RU.list) console.log('R',r.id,r.status,r.kpiTxt,'typ',Math.round(r.typ),'EGP',Math.round(r.typC));
const MS=UDI.measures(M,RU,{}); for(const m of MS.list) console.log('M',m.id,Math.round(m.npv),m.mac&&Math.round(m.mac), m.co2.toFixed(1));
console.log('NPV opt',MS.npvOpt.ids, Math.round(MS.npvOpt.npv), MS.npvOpt.capex, MS.npvOpt.nodes, 'brute', MS.npvBrute.ids);
console.log('CO2 opt',MS.co2Opt.ids, Math.round(MS.co2Opt.co2), Math.round(MS.co2Opt.npv), 'brute', MS.co2Brute.ids);
const CB=UDI.carbon(M,D,MS,{}); console.log('carbon', CB.rows.map(r=>[r.year,r.s1.toFixed(0),r.s2.toFixed(0),r.total.toFixed(0),r.intensity.toFixed(3)]), 'target',CB.target.toFixed(0),'proj',CB.projected.toFixed(0),'gap',CB.gap.toFixed(0));
})();
