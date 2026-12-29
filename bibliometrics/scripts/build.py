from pathlib import Path
from collections import Counter
import csv, json, html, base64
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets'; A.mkdir(exist_ok=True)
rows=list(csv.DictReader((ROOT/'data/publications.csv').open(encoding='utf-8')))
meta=json.loads((ROOT/'data/snapshot.json').read_text())
assert all(r['id'] and r['title'] and r['year'] for r in rows)
assert len({r['id'] for r in rows})==len(rows)
for r in rows:r['year']=int(r['year'])
journal=[r for r in rows if r['format'] in ('Journal article','Commentary / rejoinder','Correspondence')]
articles=[r for r in journal if r['format']=='Journal article']
commentary=[r for r in journal if r['format']!='Journal article']
high=[r for r in journal if r['abdc'] in ['A','A*']]
led=lambda r:r['authorship'] in ['First author','Sole author']
nlead=sum(map(led,high)); all_lead=sum(map(led,rows))
recent=sum(r['year']==max(r['year'] for r in rows) for r in rows)
years=list(range(min(r['year'] for r in rows),max(r['year'] for r in rows)+1))
navy='#173d50';teal='#087e77';gold='#bd9056';muted='#617478';grid='#e5ece8';light='#b9d8d1';gray='#c3cfcc'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':muted,'ytick.color':muted,'text.color':'#172b32','axes.labelcolor':muted,'figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white'})
def setup(ax,ygrid=True):
    ax.set_axisbelow(True);ax.grid(axis='y' if ygrid else 'x',color=grid,linewidth=.8)
    ax.tick_params(axis='both',length=0,pad=7)
def save(fig,name):
    fig.savefig(A/name,dpi=185,bbox_inches='tight',pad_inches=.10);plt.close(fig)
# Annual output, grouped consistently by format.
fig,ax=plt.subplots(figsize=(7,3.55))
bottom=np.zeros(len(years));groups=[('Journal articles',articles,teal),('Correspondence / commentary',commentary,gold),('Books, chapters, entries & resource',[r for r in rows if r not in journal],navy)]
for label,data,c in groups:
    counts=np.array([sum(r['year']==y for r in data) for y in years]);ax.bar(years,counts,bottom=bottom,color=c,width=.68,zorder=3);bottom+=counts
for y,v in zip(years,bottom):
    if v:ax.text(y,v+.15,str(int(v)),ha='center',va='bottom',fontsize=9,fontweight='bold')
setup(ax);ax.set_xticks(years);ax.set_xticklabels([str(y) for y in years],fontsize=9);ax.set_xlabel('Publication year (as listed in CV)',labelpad=8);ax.set_ylim(0,max(bottom)+1.15);ax.set_yticks(range(0,int(max(bottom))+1,2));ax.legend(handles=[Patch(facecolor=c,label=l) for l,d,c in groups],loc='lower left',bbox_to_anchor=(0,1.09),ncol=2,frameon=False,fontsize=8,handlelength=1.2);save(fig,'annual-output.png')
# A/A* years
fig,ax=plt.subplots(figsize=(7,3.55))
yr=list(range(min(r['year'] for r in high),max(years)+1))
aa=np.array([sum(r['year']==y and r['abdc']=='A' for r in journal) for y in yr]); ast=np.array([sum(r['year']==y and r['abdc']=='A*' for r in journal) for y in yr])
ax.bar(yr,aa,color=teal,width=.52,zorder=3);ax.bar(yr,ast,bottom=aa,color=navy,width=.52,zorder=3)
for y,a,s in zip(yr,aa,ast):
    if a:ax.text(y,a/2,str(a),ha='center',va='center',color='white',fontweight='bold',fontsize=10)
    if s:ax.text(y,a+s/2,str(s),ha='center',va='center',color='white',fontweight='bold',fontsize=10)
    ax.text(y,a+s+.10,str(a+s),ha='center',va='bottom',fontweight='bold' if a+s else 'normal',color=muted if not a+s else '#172b32')
setup(ax);ax.set_xticks(yr);ax.set_ylim(0,max(aa+ast)+.8);ax.set_yticks(range(0,int(max(aa+ast))+1));ax.set_ylabel('Journal contributions');ax.legend(handles=[Patch(facecolor=teal,label='A'),Patch(facecolor=navy,label='A*')],loc='lower left',bbox_to_anchor=(0,1.06),ncol=2,frameon=False,fontsize=9,handlelength=1.2);save(fig,'ranked-trajectory.png')
# Research leadership by rank
fig,ax=plt.subplots(figsize=(7,3.55))
ranks=['A*','A','B','C','Not supplied'];cats=[];cs=[]
for rank in ranks:
    rr=[r for r in journal if (r['abdc'] or 'Not supplied')==rank];cats.append(sum(map(led,rr)));cs.append(len(rr)-cats[-1])
Y=np.arange(len(ranks));ax.barh(Y,cats,color=teal,height=.53,zorder=3);ax.barh(Y,cs,left=cats,color=gray,height=.53,zorder=3)
for i,(l,o) in enumerate(zip(cats,cs)):
    if l:ax.text(l/2,i,str(l),va='center',ha='center',color='white',fontweight='bold')
    if o:ax.text(l+o/2,i,str(o),va='center',ha='center',color=navy,fontweight='bold')
    ax.text(l+o+.14,i,str(l+o),ha='left',va='center',fontsize=9,fontweight='bold')
ax.set_yticks(Y,labels=ranks);ax.invert_yaxis();ax.set_xlim(0,max(np.array(cats)+np.array(cs))+1);ax.set_xticks(range(0,max(np.array(cats)+np.array(cs))+1,2));setup(ax,False);ax.set_xlabel('Journal contributions');ax.legend(handles=[Patch(facecolor=teal,label='First / sole author'),Patch(facecolor=gray,label='Other authorship')],loc='lower left',bbox_to_anchor=(0,1.05),ncol=2,frameon=False,fontsize=9,handlelength=1.2);save(fig,'rank-authorship.png')
# Publication format
fig,ax=plt.subplots(figsize=(7,3.55))
formats=['Journal article','Commentary / rejoinder','Correspondence','Book chapter','Encyclopaedia entry','Educational resource']
labels=['Journal articles','Rejoinders / commentaries','Correspondence','Book chapters','Encyclopaedia entries','Educational resource']
counts=[sum(r['format']==f for r in rows) for f in formats];Y=np.arange(len(formats));colors=[teal,gold,gold,navy,navy,navy]
ax.barh(Y,counts,color=colors,height=.55,zorder=3)
for i,v in enumerate(counts):ax.text(v+.2,i,str(v),ha='left',va='center',fontweight='bold')
ax.set_yticks(Y,labels=labels);ax.invert_yaxis();ax.set_xlim(0,max(counts)+2);ax.set_xticks(range(0,max(counts)+1,3));ax.set_xlabel('Outputs');setup(ax,False);save(fig,'publication-formats.png')

e=html.escape
def legend(items):return '<div class="legend">'+''.join(f'<span><i class="swatch" style="background:{color}"></i>{e(label)}</span>' for color,label in items)+'</div>'
def chart(title,sub,asset,alt,caption,items=()):
    return f'<figure class="chart-card"><h3>{e(title)}</h3><p class="chart-subtitle">{e(sub)}</p><img src="assets/{asset}" alt="{e(alt)}" loading="lazy"><figcaption>{e(caption)}</figcaption></figure>'
def metric(label,value,note,feature=False):return f'<div class="metric{" feature" if feature else ""}"><div class="metric-label">{e(label)}</div><div class="metric-value">{e(str(value))}</div><div class="metric-note">{e(note)}</div></div>'
def opts(items):return ''.join(f'<option value="{e(str(v))}">{e(str(k))}</option>' for v,k in items)
def pub_row(r):
    rank=r['abdc']; typ=r['format']; cls={'A*':'astar','A':'a','B':'b','C':'c'}.get(rank,'')
    rank_order={'A*':0,'A':1,'B':2,'C':3}.get(rank,4)
    title=e(r['title']); link=r['link']; a=f'<a href="{e(link)}" target="_blank" rel="noopener">{title}</a>' if link else title
    metrics=' · '.join(t for t in [f'<strong>AJG</strong> {e(r["ajg"])}' if r['ajg'] else '',f'<strong>IF</strong> {e(r["impact_factor"])}' if r['impact_factor'] else ''] if t) or '—'
    return f'<tr data-id="{r["id"]}" data-year="{r["year"]}" data-type="{e(typ)}" data-rank="{e(rank or "Not supplied")}" data-rank-order="{rank_order}"><td class="pub-year">{r["year"]}</td><td><div class="pub-title">{a}</div><div class="meta">{e(r["authors_as_supplied"])} · <em>{e(r["venue"])}</em></div><span class="type">{e(typ)}{" · "+e(r["language"]) if r["language"] else ""}{" · link not supplied" if not link else ""}</span></td><td><span class="rank {cls}">{e(rank or "—")}</span></td><td class="{"author-lead" if led(r) else "meta"}">{e(r["authorship"])}</td><td class="metrics-cell">{metrics}</td></tr>'
rankings=Counter(r['abdc'] for r in high)
latest=max(years);latesthigh=sum(r['year']==latest for r in high); venues=len({r['venue'] for r in journal})
fragment=f'''
<main class="site-shell">
<nav class="site-nav"><a href="#top">Valério Souza Neto</a><div class="navlinks"><a href="#evidence">Evidence</a><a href="#publications">Publications</a><a href="#methodology">Methods</a></div></nav>
<header id="top" class="hero"><div><div class="eyebrow">Research portfolio</div><h1>Publications &amp;<br>bibliometric evidence</h1><p>{e(meta['name'])} · Consumer behaviour, behavioural change and wellbeing</p></div><div class="snapshot">Data snapshot<strong>{e(meta['updated'])}</strong>CV-based publication record</div></header>
<div class="metrics">
{metric("Academic and educational outputs",len(rows),f"{len(articles)} journal articles · {len(commentary)} editorial-type contributions")}
{metric("ABDC A/A* contributions",len(high),f"{rankings['A*']} A* · {rankings['A']} A",True)}
{metric("First-authored A/A*",f"{nlead}/{len(high)}",f"{nlead/len(high):.0%} of A/A* contributions")}
{metric("Outputs in "+str(latest),recent,f"{latesthigh} A/A* journal contributions")}
</div>
<div class="insight"><strong>{len(high)} A/A* contributions, {nlead} as first author.</strong> The portfolio includes {len([r for r in high if r["format"]=="Journal article"])} A/A* journal articles and {sum(r["format"]!="Journal article" for r in high)} ranked editorial-type contribution(s). The Nature correspondence is classified separately.</div>
<section id="evidence"><div class="section-head"><div><div class="section-kicker">Research trajectory</div><h2>Publication evidence</h2></div><p>Publication years and journal classifications are drawn from the CV snapshot.</p></div>
<div class="chart-grid">
{chart("Publication activity over time","Annual outputs by publication category","annual-output.png","Stacked annual bars by publication format for 2016–2026.",f"{recent} outputs are listed in {latest}. Years with no listed output remain visible.",[(teal,"Journal articles"),(gold,"Correspondence / commentary"),(navy,"Books, chapters, entries & resource")])}
{chart("A/A* publication trajectory","ABDC-ranked journal contributions, by year","ranked-trajectory.png","Annual A and A* journal contributions: "+", ".join(f"{y}: {a} A, {b} A*" for y,a,b in zip(yr,aa,ast))+".",f"{latesthigh} of the {len(high)} A/A* contributions are listed in {latest}. Includes ranked correspondence and commentaries, if applicable.",[(teal,"A"),(navy,"A*")])}
{chart("Authorship within ABDC tiers","Journal contributions, including correspondence and commentary","rank-authorship.png","Horizontal stacked bars for first or sole authorship and other authorship by rank.",f"{nlead}/{len(high)} A/A* contributions are first-authored. Authorship position is a proxy, not proof of intellectual leadership.",[(teal,"First / sole author"),(gray,"Other authorship")])}
{chart("Composition of the portfolio","Output types, with editorial contributions separately identified","publication-formats.png","Counts of journal articles, rejoinders, correspondence, chapters, entries and educational resource.",f"{len(journal)} journal-based outputs in {venues} distinct journal venues; {len(rows)-len(journal)} other academic or educational outputs.")}
</div>
<div class="split"><div class="mini"><h3>Authorship across the entire portfolio</h3><div class="mini-stats"><div><strong>{all_lead}/{len(rows)}</strong><small>First or sole author</small></div><div><strong>{all_lead/len(rows):.0%}</strong><small>Share of outputs</small></div></div><p>{sum(r["authorship"]=="First author" for r in rows)} first-authored and {sum(r["authorship"]=="Sole author" for r in rows)} sole-authored outputs.</p></div><div class="mini"><h3>Citation indicators · CV-reported</h3><div class="mini-stats"><div><strong>{meta["citations"]}</strong><small>Citations</small></div><div><strong>{meta["h_index"]}</strong><small>h-index</small></div></div><p>CV snapshot; not independently verified or recalculated. No article-level citation data supplied.</p></div></div>
</section>
<section id="publications"><div class="section-head"><div><div class="section-kicker">Publication record</div><h2>Explore all {len(rows)} outputs</h2></div><p>Search by title or venue, filter by category or year, and open the supplied reference links.</p></div>
<div class="table-card"><div class="controls"><label class="control search">Search publications<input id="pub-search" type="search" placeholder="Title, journal, author…"></label>
<label class="control">Output type<select id="pub-type">{opts([("","All types")]+[(f,f) for f in formats])}</select></label>
<label class="control">ABDC<select id="pub-rank">{opts([("","All rankings"),("A/A*","A or A*"),("A*","A*"),("A","A"),("B","B"),("C","C"),("Not supplied","Not supplied")])}</select></label>
<label class="control">Year<select id="pub-year">{opts([("","All years")]+[(y,y) for y in sorted(set(r["year"] for r in rows),reverse=True)])}</select></label>
<label class="control">Sort<select id="pub-sort">{opts([("newest","Newest first"),("oldest","Oldest first"),("rank","ABDC ranking")])}</select></label></div>
<div class="result-line"><span id="pub-count" aria-live="polite">{len(rows)} outputs</span><a href="data/publications.csv" download>Download CSV</a></div>
<div class="table-scroll"><table class="pub"><thead><tr><th scope="col">Year</th><th scope="col">Publication</th><th scope="col">ABDC</th><th scope="col">Authorship</th><th scope="col">Journal metrics</th></tr></thead><tbody id="pub-body">
{''.join(pub_row(r) for r in sorted(rows,key=lambda r:(-r["year"],int(r["id"]))))}
</tbody></table></div><div id="pub-empty" class="no-results">No publications match these filters.</div></div></section>
<section id="methodology" class="notes"><h2>Data and interpretation</h2><ul>
<li><strong>Source:</strong> the author-supplied publication list and CV dated {e(meta["updated"])}. No third-party bibliographic or citation database was queried. Years follow the list, not DOI registration or online-first dates.</li>
<li>Journal articles are counted separately from the Tourism Management rejoinder and Nature correspondence. The online Marketing Analytics resource is classified as educational, not as a peer-reviewed monograph. The data include the records exactly as supplied; status and author lists were not independently verified.</li>
<li>ABDC, AJG (formerly ABS), and impact factors are journal-level indicators as supplied, not article-level measures. Ranking editions and IF reference years were not provided. Missing metrics mean not supplied, not necessarily unranked or zero. Other output types are not assigned journal rankings.</li>
<li>First-authorship counts use the author position evident in the supplied references; sole authorship is kept separate in the detailed record. First or sole position is a descriptive indicator, not a definitive measure of contribution.</li>
<li>{e(meta["citation_note"])} The page is a dated snapshot, not a live citation tracker.</li>
</ul></section>
<footer class="footer"><span>{e(meta["name"])} · Updated {e(meta["updated"])}</span><span><a href="data/publications.csv">Dataset</a> · <a href="#top">Back to top</a></span></footer>
</main>
'''
css=(A/'styles.css').read_text(); js=(A/'dashboard.js').read_text()
doc=lambda body,style,script:f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="CV-based publications and bibliometric evidence for Valério Rodrigues de Souza Neto, updated 29 December 2026."><title>Publications & Bibliometric Evidence | Valério Souza Neto</title>{style}</head><body>{body}{script}</body></html>'
(ROOT/'index.html').write_text(doc(fragment,'<link rel="stylesheet" href="assets/styles.css">','<script src="assets/dashboard.js"></script>'),encoding='utf-8')
# Single-file offline preview has embedded charts, dataset and JS.
embedded=fragment
for f in A.glob('*.png'):
    embedded=embedded.replace(f'assets/{f.name}','data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode())
datauri='data:text/csv;base64,'+base64.b64encode((ROOT/'data/publications.csv').read_bytes()).decode()
embedded=embedded.replace('href="data/publications.csv"','href="'+datauri+'" download="publications.csv"')
(ROOT/'preview.html').write_text(doc(embedded,'<style>'+css+'</style>','<script>'+js+'</script>'),encoding='utf-8')
# Optional Quarto wrapper; no Python/R execution at render time.
(ROOT/'index.qmd').write_text('---\ntitle: "Publications and bibliometric evidence"\nformat:\n  html:\n    page-layout: full\n    toc: false\n    css: assets/styles.css\n    theme: none\n---\n\n```{=html}\n'+fragment+'\n<script src="assets/dashboard.js"></script>\n```\n',encoding='utf-8')
md=['# Publications and bibliometric evidence',f'**{meta["name"]}** · Updated {meta["updated"]}',f'**{len(rows)}** outputs · **{len(journal)}** journal-based contributions · **{len(high)}** ABDC A/A* ({nlead} first-authored) · **{recent}** listed in {latest}.','## Publication activity','![Annual publication activity](assets/annual-output.png)','## A/A* trajectory','![A/A* trajectory](assets/ranked-trajectory.png)','## Authorship and publication format','![Authorship by ABDC rank](assets/rank-authorship.png)','![Publication types](assets/publication-formats.png)',f'**CV-reported citation indicators:** {meta["citations"]} citations; h-index {meta["h_index"]}. {meta["citation_note"]}','## Complete publication record','| Year | Publication | Type | ABDC | Authorship | AJG | IF |','|---|---|---|---|---|---|---|']
for r in sorted(rows,key=lambda r:(-r['year'],int(r['id']))):
    t=r['title'].replace('|','\\|'); t=f'[{t}]({r["link"]})' if r['link'] else t
    md.append(f'| {r["year"]} | {t}. *{r["venue"]}* | {r["format"]} | {r["abdc"] or "—"} | {r["authorship"]} | {r["ajg"] or "—"} | {r["impact_factor"] or "—"} |')
md+=['## Methodology','Source: supplied publication list and CV dated 29 December 2026. Output years follow the CV. The two editorial-type contributions and educational resource are classified separately. ABDC, AJG and IF are supplied journal metrics; editions, metric years and citation indicators have not been independently verified. Missing metrics mean not supplied. Authorship position is descriptive; it does not establish contribution.', '[Download the source CSV](data/publications.csv).']
(ROOT/'bibliometrics.md').write_text('\n'.join(ln if ln.startswith('|') else ln+'\n' for ln in md)+'\n',encoding='utf-8')
print('Built static site, offline preview, optional Quarto page and Markdown; '+str(len(rows))+' outputs, '+str(len(high))+' A/A*, '+str(nlead)+' first-authored A/A*.')
