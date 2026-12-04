/* MarginPilot: calculator inputs never leave the browser. */
(()=>{'use strict';
const money=n=>Number.isFinite(n)?new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'}).format(n):'—';
const number=n=>new Intl.NumberFormat('en-US',{maximumFractionDigits:1}).format(n);
const id=x=>document.getElementById(x);
const read=(form,name)=>{const el=form.elements.namedItem(name);const n=Number(el&&el.value);return Number.isFinite(n)&&n>=0?n:NaN};
const show=(key,message)=>{const el=id(key+'-message');if(el)el.textContent=message||''};
const safe=(x)=>Number.isFinite(x)&&x>=0&&x<=1e12;
let latestQuote=null;
function quote(){const f=id('quote-form');const hours=read(f,'hours'),labor=read(f,'labor'),materials=read(f,'materials'),overhead=read(f,'overhead'),margin=read(f,'margin');
const cost=hours*labor+materials+overhead;const price=cost/(1-margin/100);if(!safe(cost)||!safe(price)||margin>95){id('quote-result').textContent='—';show('quote','Enter valid nonnegative costs and a margin between 0% and 95%.');latestQuote=null;return}
const profit=price-cost;id('quote-result').textContent=money(price);id('quote-cost').textContent=money(cost);id('quote-profit').textContent=money(profit);id('quote-margin').textContent=margin.toFixed(1)+'%';id('quote-bar').style.width=margin+'%';show('quote',cost===0?'No job costs entered. Include real costs before sending a quote.':'');
latestQuote={job:String(f.elements.namedItem('job').value||'Service job').slice(0,80),materials,hours,labor,overhead,margin,cost,price,profit};
}
function breakEven(){const f=id('break-form'),fixed=read(f,'fixed'),price=read(f,'price'),variable=read(f,'variable');const contribution=price-variable;
if(!safe(fixed)||!safe(price)||!safe(variable)||!Number.isFinite(contribution)){show('break','Enter valid costs and selling prices.');id('break-result').textContent='—';return}
id('break-contribution').textContent=money(contribution);
if(contribution<=0){id('break-result').textContent='Not possible';id('break-revenue').textContent='—';id('break-profit').textContent='—';show('break','Price must exceed variable cost per job to cover monthly fixed costs.');return}
const jobs=Math.ceil(fixed/contribution);if(!safe(jobs)){show('break','The result exceeds the supported range.');id('break-result').textContent='—';return}
id('break-result').textContent=number(jobs)+(jobs===1?' job':' jobs');
id('break-revenue').textContent=money(jobs*price);id('break-profit').textContent=money(jobs*contribution-fixed);show('break',fixed===0?'No fixed costs entered. Your break-even volume is zero if your contribution is positive.':'');
}
function hourly(){const f=id('hourly-form'),pay=read(f,'pay'),overhead=read(f,'overhead'),hours=read(f,'hours'),weeks=read(f,'weeks');const billable=hours*weeks;const target=(pay+overhead)*12;const rate=target/billable;
if(!safe(target)||!safe(billable)||billable===0||weeks>52||!safe(rate)){id('hourly-result').textContent='—';show('hourly','Enter valid figures with at least one billable hour and 1–52 working weeks.');return}
id('hourly-result').textContent=money(rate)+'/hr';id('hourly-hours').textContent=number(billable);id('hourly-required').textContent=money(target);id('hourly-weekly').textContent=money(target/weeks);show('hourly','');
}
function download(){quote();if(!latestQuote)return;const q=latestQuote;const rows=[['Item','Value'],['Job',q.job],['Materials',q.materials],['Hours',q.hours],['Labor per hour',q.labor],['Overhead',q.overhead],['Target gross margin (%)',q.margin],['Estimated job cost',q.cost.toFixed(2)],['Recommended quote',q.price.toFixed(2)],['Estimated gross profit',q.profit.toFixed(2)],['Note','Estimates only. Excludes taxes and unlisted expenses.']];const escapeCell=v=>'"'+String(v).replace(/"/g,'""')+'"';const blob=new Blob([rows.map(r=>r.map(escapeCell).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8;'});const link=document.createElement('a');const href=URL.createObjectURL(blob);link.href=href;link.download='marginpilot-job-quote.csv';document.body.appendChild(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(href),1000)}
document.querySelectorAll('[data-tool]').forEach(btn=>btn.addEventListener('click',()=>{const active=btn.dataset.tool;document.querySelectorAll('[data-tool]').forEach(b=>{const selected=b===btn;b.classList.toggle('active',selected);b.setAttribute('aria-selected',String(selected));b.tabIndex=selected?0:-1});document.querySelectorAll('.tool-panel').forEach(p=>p.classList.toggle('hidden',p.id!=='panel-'+active));}));
for(const [f,fn] of [['quote-form',quote],['break-form',breakEven],['hourly-form',hourly]]){const form=id(f);form.addEventListener('input',fn);form.addEventListener('submit',e=>e.preventDefault());fn()}
id('download-quote').addEventListener('click',download);id('print-quote').addEventListener('click',()=>window.print());id('year').textContent=new Date().getFullYear();
function addText(parent,tag,str,cls){const node=document.createElement(tag);if(cls)node.className=cls;node.textContent=str;parent.appendChild(node);return node}
let articles=[];
async function load(){try{const [siteResp,articleResp]=await Promise.all([fetch('./data/site.json',{cache:'no-store'}),fetch('./data/articles.json',{cache:'no-store'})]);if(!siteResp.ok||!articleResp.ok)throw Error('missing config');const cfg=await siteResp.json();const data=await articleResp.json();if(typeof cfg.hero_title==='string')id('hero-heading').replaceChildren(document.createTextNode(cfg.hero_title));if(typeof cfg.hero_description==='string')id('hero-description').textContent=cfg.hero_description;
const link=id('product-link');if(typeof cfg.checkout_url==='string'&&/^https:\/\/[^/\s]+/i.test(cfg.checkout_url)){link.href=cfg.checkout_url;link.classList.remove('hidden');id('product-status').textContent='Service Profit Toolkit · '+money(cfg.product_price||29)+' · Secure third-party checkout';}else{id('product-status').textContent='Paid toolkit coming later. Free tools are available now.'}
articles=Array.isArray(data)?data.filter(a=>a&&typeof a.title==='string'&&Array.isArray(a.sections)):[];renderArticles()}catch(e){id('article-list').textContent='Guides are temporarily unavailable. The free calculators still work.'}}
function renderArticles(){const wrap=id('article-list');wrap.replaceChildren();articles.forEach((a,i)=>{const card=document.createElement('article');card.className='article-card';addText(card,'span','GUIDE / '+String(i+1).padStart(2,'0'),'article-number');addText(card,'h3',a.title);addText(card,'p',a.description||'Practical business guidance.');const open=addText(card,'button','Read guide →');open.type='button';open.addEventListener('click',()=>openArticle(i));wrap.appendChild(card)})}
function openArticle(index){const a=articles[index];if(!a)return;const area=id('article-content');area.replaceChildren();addText(area,'p','MARGINPILOT / PRACTICAL GUIDE','article-number');addText(area,'h2',a.title);addText(area,'p',a.description||'');a.sections.forEach(s=>{if(!s||typeof s.heading!=='string'||typeof s.body!=='string')return;addText(area,'h3',s.heading);addText(area,'p',s.body)});id('article-reader').classList.remove('hidden');id('article-list').classList.add('hidden');id('article-reader').scrollIntoView({behavior:'smooth',block:'start'})}
id('close-article').addEventListener('click',()=>{id('article-reader').classList.add('hidden');id('article-list').classList.remove('hidden')});load();
})();