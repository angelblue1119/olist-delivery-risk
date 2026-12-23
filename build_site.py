"""Build an offline dashboard and README chart using only the Python standard library."""
from pathlib import Path
import csv, json
root = Path(__file__).resolve().parent
def read(name):
    with (root/name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
rows=read('capacity.csv')
groups=[[x['month'][-1],x['state'],x['lane']=='Interstate',x['window'],int(x['n']),int(x['late'])] for x in read('segments.csv')]
budgets={}
for x in rows:
    b=budgets.setdefault(x['cap'],dict(checks=int(x['review']),random=float(x['random'])))
    b[x['model']]=int(x['hits'])
assert sum(x[4] for x in groups)==18603 and sum(x[5] for x in groups)==672
docs=root/'docs'
docs.mkdir(exist_ok=True)
page=(root/'site.template.html').read_text(encoding='utf8')
(docs/'index.html').write_text(page.replace('DATA_ROWS',json.dumps(groups)).replace('BUDGETS',json.dumps(budgets)),encoding='utf8')
(docs/'report.html').write_bytes((root/'Report.html').read_bytes())
b=budgets['10']
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 386" width="960" height="386" font-family="Arial,sans-serif"><rect width="960" height="386" fill="#102c34"/><g fill="#fbfaf4"><text x="42" y="48" font-size="16" letter-spacing="2" fill="#96e0ca">OLIST   /   BRAZIL     •     JUNE–AUGUST 2018</text><text x="42" y="96" font-weight="bold" font-size="31">Late orders found in 1,857 daily review slots</text>']
for j,(k,label) in enumerate([('Shortest','Shortest promise'),('Logistic','Logistic regression'),('Forest','Random forest'),('random','Random average')]):
    y=150+49*j
    svg.append(f'<text x="42" y="{y}" font-size="20">{label}</text><rect x="265" y="{y-18}" width="{b[k]*3.6}" height="20" fill="{["#f9bd68","#91dfc8","#74b9b3","#839ba0"][j]}"/><text x="{280+b[k]*3.6}" y="{y}" font-size="22">{round(b[k],1)}</text>')
svg.append('<text x="42" y="353" font-size="17" fill="#c6d6d6">10% daily capacity   /   672 late deliveries   /   Random average across 2,000 simulations</text></g></svg>')
(root/'comparison.svg').write_text(''.join(svg).replace('1,857 daily review slots','1,857 checks'),encoding='utf8')
