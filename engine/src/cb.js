const fs=require('fs');const html=fs.readFileSync('/home/claude/udi-demo/UDI_Demo.html','utf8');
const UDI=new Function(html.match(/<script id="udi-engine">([\s\S]*?)<\/script>/)[1]+'\nreturn UDI;')();
const raw=JSON.parse(html.match(/<script id="udi-example" type="application\/json">([\s\S]*?)<\/script>/)[1]);
(async()=>{const M=UDI.buildModel(raw).model,V=UDI.vee(M),D=await UDI.dispatch(M,V.cleaned,{});const HV=UDI.hvac(M,D,{exponent:3});const RU=UDI.rules(M,V,D,HV);const MS=UDI.measures(M,RU,{});
const CB=UDI.carbon(M,D,MS,{portfolio:MS.npvOpt,includePressure:false});console.log(CB.dispCO2,CB.portCO2,CB.projected,CB.target,CB.gap,CB.closedPct, CB.rep.s2/CB.rep.total);})();
