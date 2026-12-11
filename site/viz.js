// Small dependency-free chart helpers. All labels are inserted as text.
const NS='http://www.w3.org/2000/svg';
export const h=(tag,attrs={},...kids)=>{const n=document.createElement(tag);for(const[k,v]of Object.entries(attrs)){if(k==='text')n.textContent=v;else if(k==='class')n.className=v;else n.setAttribute(k,v)}n.append(...kids.filter(k=>k!=null));return n};
export const s=(tag,attrs={},text)=>{const n=document.createElementNS(NS,tag);for(const[k,v]of Object.entries(attrs))n.setAttribute(k,v);if(text!=null)n.textContent=text;return n};
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();

let tipNode;
export function tip(event,title,rows){
  tipNode=tipNode||document.body.appendChild(h('div',{class:'tip',role:'status'}));
  tipNode.replaceChildren(h('div',{class:'t',text:title}),...rows.map(r=>{const d=h('div');if(r.color){const k=h('i');k.style.background=r.color;d.append(k)}d.append(h('b',{text:r.value}),document.createTextNode(' '+r.label));return d}));
  tipNode.style.display='block';
  const box=event.target.getBoundingClientRect?event.target.getBoundingClientRect():{left:0,top:0};
  const x=event.clientX??box.left+box.width/2,y=event.clientY??box.top;
  const w=tipNode.offsetWidth,ht=tipNode.offsetHeight;
  tipNode.style.left=Math.max(8,Math.min(innerWidth-w-8,x+14))+'px';
  tipNode.style.top=Math.max(8,y-ht-12)+'px';
}
export const untip=()=>{if(tipNode)tipNode.style.display='none'};
function hover(node,title,rows){
  node.addEventListener('pointermove',e=>tip(e,title,rows));node.addEventListener('pointerleave',untip);
  node.addEventListener('focus',e=>tip(e,title,rows));node.addEventListener('blur',untip);
}

export function legend(items){return h('div',{class:'legend'},...items.map(i=>{const k=h('i',i.line?{class:'line'}:{});k.style.background=i.color;return h('span',{},k,document.createTextNode(i.name))}))}

export function tableView(headers,rows){
  const t=h('table',{},h('thead',{},h('tr',{},...headers.map(x=>h('th',{text:x})))),h('tbody',{},...rows.map(r=>h('tr',{},...r.map((c,i)=>h('td',i&&typeof c==='number'?{class:'num',text:String(c)}:{text:c==null?'—':String(c)}))))));
  return h('details',{},h('summary',{text:'Table view'}),h('div',{class:'scroll'},t));
}

// Ranked horizontal bars on one zero baseline. rows: {label, sub, value, note}
export function bars(node,rows,fmt){
  const lo=Math.min(0,...rows.map(r=>r.value)),hi=Math.max(0,...rows.map(r=>r.value)),span=(hi-lo)||1,zero=(0-lo)/span*100;
  const scale=1; // the value label sits in the plot's right margin (viz.css)
  const grid=h('div',{class:'bars'});
  for(const r of rows){
    const plot=h('div',{class:'plot',tabindex:'0','aria-label':`${r.label}: ${fmt(r.value)}`});
    const w=Math.abs(r.value)/span*100*scale,z=zero*scale,left=r.value<0?z-w:z;
    const bar=h('div',{class:'bar'});bar.style.left=left+'%';bar.style.width=w+'%';bar.style.borderRadius=r.value<0?'4px 0 0 4px':'0 4px 4px 0';
    const zl=h('div',{class:'zero'});zl.style.left=z+'%';
    const val=h('div',{class:'val',text:fmt(r.value)});val.style.left=`calc(${Math.max(z,left+w)}% + 6px)`;
    plot.append(bar,zl,val);hover(plot,r.label,[{value:fmt(r.value),label:r.note||''}]);
    grid.append(h('div',{class:'name',title:r.label},document.createTextNode(r.label+' '),h('span',{text:r.sub||''})),plot);
  }
  node.replaceChildren(grid);
}

const nice=(max,n=4)=>{const raw=max/n,p=10**Math.floor(Math.log10(raw)),m=[1,2,5,10].find(m=>m*p>=raw)*p;const out=[];for(let v=0;v<=max+1e-9;v+=m)out.push(v);if(out[out.length-1]<max)out.push(out[out.length-1]+m);return out};

// Stacked columns. cols: [{label, parts:[{name,color,value}]}]
export function columns(node,cols){
  const W=Math.max(320,node.clientWidth),H=240,m={l:34,r:8,t:18,b:28},pw=W-m.l-m.r,ph=H-m.t-m.b;
  const totals=cols.map(c=>c.parts.reduce((a,p)=>a+p.value,0)),ticks=nice(Math.max(1,...totals)),top=ticks[ticks.length-1];
  const y=v=>m.t+ph-v/top*ph,band=pw/cols.length,bw=Math.min(24,band*.6),svg=s('svg',{viewBox:`0 0 ${W} ${H}`,height:H,role:'img','aria-label':'Stacked columns; see table view for values'});
  for(const t of ticks){svg.append(s('line',{x1:m.l,x2:W-m.r,y1:y(t),y2:y(t),stroke:css(t?'--grid':'--axis'),'stroke-width':1}),s('text',{x:m.l-8,y:y(t)+4,'text-anchor':'end'},String(t)))}
  cols.forEach((c,i)=>{
    const cx=m.l+band*i+band/2;let base=0;const live=c.parts.filter(p=>p.value>0);
    live.forEach((p,j)=>{
      const y0=y(base),y1=y(base+p.value),topSeg=j===live.length-1,gap=j?2:0,hgt=Math.max(1,y0-y1-gap),x=cx-bw/2,r=topSeg?Math.min(4,hgt):0;
      const d=`M${x},${y0-gap}v${-(hgt-r)}q0,${-r} ${r},${-r}h${bw-2*r}q${r},0 ${r},${r}v${hgt-r}z`;
      const seg=s('path',{d,fill:p.color,tabindex:0,'aria-label':`${c.label}, ${p.name}: ${p.value}`});seg.style.outline='none';
      seg.addEventListener('pointerenter',()=>seg.setAttribute('fill-opacity',.8));seg.addEventListener('pointerleave',()=>seg.removeAttribute('fill-opacity'));
      hover(seg,c.label,[{color:p.color,value:String(p.value),label:p.name}]);svg.append(seg);base+=p.value;
    });
    if(totals[i])svg.append(s('text',{x:cx,y:y(totals[i])-6,'text-anchor':'middle',class:'strong'},String(totals[i])));
    svg.append(s('text',{x:cx,y:H-8,'text-anchor':'middle'},c.short||c.label));
  });
  node.replaceChildren(svg);
}

// Time-series lines with a crosshair. series: [{name,color,values:[number]}]; dates: [Date]
export function lines(node,dates,series,o={}){
  const W=Math.max(320,node.clientWidth),H=o.height||300,ends=series.length>1&&W>520,m={l:52,r:ends||(o.reserve&&W>520)?78:14,t:12,b:28},pw=W-m.l-m.r,ph=H-m.t-m.b;
  const all=series.flatMap(x=>x.values);let lo=o.min??Math.min(...all),hi=o.max??Math.max(...all);
  const f=o.log?Math.log10:v=>v;let ticks;
  if(o.log){const a=Math.floor(Math.log10(lo)),b=Math.ceil(Math.log10(hi));ticks=[];for(let e=a;e<=b;e++)for(const k of(b-a>3?[1]:[1,2,5])){const v=k*10**e;ticks.push(v)}ticks=ticks.filter((v,i)=>(i+1<ticks.length&&ticks[i+1]>lo)&&(i===0||ticks[i-1]<hi)||(v>=lo&&v<=hi));if(ticks.length<2)ticks=[lo,hi];lo=Math.min(lo,ticks[0]);hi=Math.max(hi,ticks[ticks.length-1])}
  else{const step=nice(hi-lo,4)[1];lo=Math.floor(lo/step)*step;hi=Math.ceil(hi/step)*step;ticks=[];for(let v=lo;v<=hi+1e-9;v+=step)ticks.push(+v.toFixed(10))}
  const t0=+dates[0],t1=+dates[dates.length-1],x=d=>m.l+(d-t0)/(t1-t0)*pw,y=v=>m.t+ph-(f(v)-f(lo))/((f(hi)-f(lo))||1)*ph;
  const svg=s('svg',{viewBox:`0 0 ${W} ${H}`,height:H,role:'img','aria-label':(o.label||'Line chart')+'; see table view for values'});
  for(const t of ticks){const base=o.baseline!=null&&t===o.baseline;svg.append(s('line',{x1:m.l,x2:W-m.r,y1:y(t),y2:y(t),stroke:css(base?'--axis':'--grid'),'stroke-width':1}),s('text',{x:m.l-8,y:y(t)+4,'text-anchor':'end'},o.fmt(t)))}
  const y0=dates[0].getFullYear(),y1=dates[dates.length-1].getFullYear(),ys=[1,2,5,10,20].find(k=>(y1-y0)/k<=pw/70)||25;
  for(let yr=Math.ceil((y0+.01)/ys)*ys;yr<=y1;yr+=ys){const d=new Date(Date.UTC(yr,0,1));if(d<dates[0])continue;svg.append(s('text',{x:x(d),y:H-8,'text-anchor':'middle'},String(yr)))}
  for(const sr of series){
    let d='';sr.values.forEach((v,i)=>{const px=x(dates[i]),py=y(v);d+=i?(o.step?`H${px}V${py}`:`L${px},${py}`):`M${px},${py}`});
    svg.append(s('path',{d,fill:'none',stroke:sr.color,'stroke-width':2,'stroke-linejoin':'round','stroke-linecap':'round'}));
  }
  if(ends){const pos=series.map(sr=>y(sr.values[sr.values.length-1])).sort((a,b)=>a-b);if(pos.every((p,i)=>!i||p-pos[i-1]>=14))for(const sr of series)svg.append(s('text',{x:W-m.r+8,y:y(sr.values[sr.values.length-1])+4,class:'strong'},sr.name))}
  const cross=s('line',{y1:m.t,y2:m.t+ph,stroke:css('--axis'),'stroke-width':1,visibility:'hidden'}),dots=series.map(sr=>s('circle',{r:5,fill:sr.color,stroke:css('--surface'),'stroke-width':2,visibility:'hidden'}));
  const hit=s('rect',{x:m.l,y:m.t,width:pw,height:ph,fill:'transparent'});svg.append(cross,...dots,hit);
  hit.addEventListener('pointermove',e=>{
    const box=svg.getBoundingClientRect(),t=t0+((e.clientX-box.left)/box.width*W-m.l)/pw*(t1-t0);
    let i=0,best=Infinity;dates.forEach((d,k)=>{const g=Math.abs(d-t);if(g<best){best=g;i=k}});
    const px=x(dates[i]);cross.setAttribute('x1',px);cross.setAttribute('x2',px);cross.setAttribute('visibility','visible');
    dots.forEach((c,k)=>{c.setAttribute('cx',px);c.setAttribute('cy',y(series[k].values[i]));c.setAttribute('visibility','visible')});
    tip(e,dates[i].toISOString().slice(0,10),series.map(sr=>({color:sr.color,value:(o.tipFmt||o.fmt)(sr.values[i]),label:sr.name})));
  });
  hit.addEventListener('pointerleave',()=>{untip();cross.setAttribute('visibility','hidden');dots.forEach(c=>c.setAttribute('visibility','hidden'))});
  node.replaceChildren(svg);
}

export function onResize(fn){let w=innerWidth,t;addEventListener('resize',()=>{if(innerWidth===w)return;w=innerWidth;clearTimeout(t);t=setTimeout(fn,150)})}
export const nav=current=>h('nav',{},...[['index.html','Market terminal'],['allocation.html','Capital allocation'],['track.html?t=ai-venture','AI Venture'],['track.html?t=longevity','Longevity']].map(([href,name])=>h('a',name===current?{href,'aria-current':'page',text:name}:{href,text:name})));
