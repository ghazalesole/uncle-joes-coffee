"""Regenerate index.html and the SVG figures. Run with Python 3.9+."""
from pathlib import Path
from decimal import Decimal as D
from datetime import date, timedelta
from html import escape
from analysis import read, pos_totals, topic_summary, forecast_summary, first_qualifying_check
import json

ROOT = Path(__file__).resolve().parents[1]
GREEN, INK, RUST, FAINT, PAPER, GOLD = '#096256','#132f2b','#b34c27','#dae4dc','#fffdf8','#d9a552'
SLATE = '#50645e'


def start(w, h, title, desc):
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" '
            f'role="img" aria-label="{escape(title)}" font-family="Arial, Helvetica, sans-serif">'
            f'<title>{escape(title)}</title><desc>{escape(desc)}</desc>'
            f'<rect width="{w}" height="{h}" rx="12" fill="{PAPER}"/>')


def t(x, y, s, size=18, ink=INK, weight=400, anchor='start', spacing=0):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{spacing}" fill="{ink}">{escape(str(s))}</text>')


def line(x,y,x2,y2,color=FAINT,stroke=1,dash=''):
    return f'<path d="M{x} {y}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="{stroke}" stroke-dasharray="{dash or "none"}"/>'


def rect(x,y,w,h,color=FAINT,r=4):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'


def dot(x,y,r,fill,edge=PAPER):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{edge}" stroke-width="2"/>'


def arrow(x,y,end):
    return line(x,y,end-5,y,SLATE,2)+f'<path d="M{end-8},{y-5}l8,5 -8,5" fill="none" stroke="{SLATE}" stroke-width="2"/>'


def save(name,svg):
    svg+='</svg>'
    (ROOT/'assets'/f'{name}.svg').write_text(svg,encoding='utf-8')
    return svg


def architecture():
    a=start(980,416,'How sales and reviews move through Google Cloud',
            'Historical files and live streams reach BigQuery. Ratings drive alerts, while Gemini labels comments for Looker Studio.')
    sections=[(19,'INPUT'),(239,'INGESTION'),(500,'BIGQUERY'),(745,'USE')]
    for x,label in sections:
        a+=t(x,30,label,15,SLATE,700,spacing=1.6)
    rows=[
        [('Sales files','3 POS formats'),('Cloud Storage','Eventarc to Cloud Run'),('Raw and clean data','Daily reconciliation'),('Daily sales','BigQuery ML forecast')],
        [('Live orders','Register events'),('Pub/Sub','Sales subscription'),('Sales stream','Combined sales view'),('Store comparisons','Feed and drink checks')],
        [('Review text','Customer comments'),('Pub/Sub','Review subscription'),('Review stream','Gemini labels text'),('Looker Studio','Review trends')],
        [('Star ratings','Same review feed'),('Pub/Sub','Review subscription'),('Scheduled SQL','Count one-star ratings'),('Cloud Monitoring','Email to investigate')]
    ]
    for i,row in enumerate(rows):
        y=48+85*i
        for j,((title,caption),(x,_)) in enumerate(zip(row,sections)):
            width=[192,232,216,218][j]
            fill=('#f0f2ed' if j<2 else '#e0efe9') if i<3 else ('#faebdf' if j<3 else RUST)
            a+=rect(x,y,width,70,fill,7)
            a+=t(x+12,y+28,title,18,PAPER if i==3 and j==3 else INK,700)
            a+=t(x+12,y+51,caption,16,PAPER if i==3 and j==3 else '#39524b')
            if j!=3: a+=arrow(x+width+4,y+35,sections[j+1][0]-5)
    a+=t(20,402,'I combined historical and live sales for reporting. The last two rows use fields from the same review.',17,SLATE)
    return save('architecture',a)


reviews=read('reviews')
audit=read('audit')
scores=read('evaluation')
incident=read('incident')
days=read('forecast')
sources, overall = pos_totals(read('pos'))
paired = topic_summary(read('topic_pairs'))
full = forecast_summary(days)
next_days = forecast_summary(days, after=date(2026,11,30))
rule, = read('rule')
assert [int(v) for v in rule.values()] == [15,60,2,1]
assert overall[:2] == (387452, D('3966591.67'))
assert len(sources) == 3 and all(round(row[2],2) == D('10.24') for row in sources.values())
assert set(sources) == {row['pos'] for row in audit}
assert paired['initial']==46 and paired['revised']==48 and paired['unique_texts']==48
assert paired['gained_match']==2 and paired['lost_match']==0
assert first_qualifying_check(incident,2)=='14:22' and first_qualifying_check(incident,3)=='14:37'
assert full['low']==8 and full['high']==3 and next_days['inside']==9
for dimension in ('topic','sentiment'):
    for field,den in [('chain_count',673),('incident_count',8)]:
        assert sum(int(r[field]) for r in reviews if r['dimension']==dimension)==den
assert all(int(r['days_checked'])==377 and int(r['order_count_mismatches'])==int(r['sales_total_mismatches'])==0 for r in audit)
assert len(audit)==len({r['pos'] for r in audit})==3
assert [(int(r['initial_agreements']),int(r['revised_agreements']),int(r['review_count'])) for r in scores]==[(50,50,50),(46,48,50)]


def sales_chart():
    a = start(980, 238, "Orders and sales by point-of-sale system",
              "In the November 8 snapshot, all three systems averaged $10.24 per order after rounding. JoePOS recorded nearly twice as many orders as Wabash.")
    for x, name, al in [(18,'SYSTEM','start'),(205,'ORDER VOLUME','start'),(584,'ORDERS','end'),(791,'SALES','end'),(960,'PER ORDER','end')]:
        a += t(x,30,name,15,SLATE,700,al,1.1)
    for i,(name,(count,amount,aov)) in enumerate(sorted(sources.items(),key=lambda item:-item[1][0])):
        y=68+40*i
        a+=t(18,y+5,name,20,INK,600)
        a+=rect(205,y-10,248,17,'#e2ebe6',3)+rect(205,y-10,round(248*count/180000,2),17,GREEN,3)
        a+=t(584,y+5,f'{count:,}',20,INK,500,'end')+t(791,y+5,f'${amount:,.2f}',20,INK,500,'end')
        a+=t(960,y+5,f'${aov:.2f}',20,INK,500,'end')
    a+=line(18,177,961,177)
    for x, value in [(18,'All systems'),(584,f'{overall[0]:,}'),(791,f'${overall[1]:,.2f}'),(960,f'${overall[2]:.2f}')]:
        a+=t(x,211,value,21,GREEN,700,'start' if x==18 else 'end')
    return save('sales',a)


def timeline():
    a=start(980,152,'Sylvania incident, December 3, 2026, Eastern time',
            'Two one-star reviews by 2:22 p.m. Eight by 2:37 p.m. Monitoring opened the incident at 2:44 p.m.')
    a+=line(58,70,915,70,'#bdccc3',3)
    for ix,(x,record,label) in enumerate(zip([58,326,728,915],incident,['First one-star rating','Two ratings','Eight ratings','Alert'])):
        time=record['dec_3_2026_et'].replace('14:','2:')
        anchor=['start','middle','middle','end'][ix]
        a+=dot(x,70,10,RUST if ix==3 else GREEN)
        a+=t(x,44,time+' pm',24,INK,700,anchor)
        a+=t(x,111,label,19,RUST if ix==3 else INK,700,anchor)
        if ix in [1,2]:
            a+=t(x,136,'Reconstructed count',15,SLATE,400,anchor)
    return save('incident',a)


def compare():
    a=start(980,352,'Review topics across the chain and in the one-star incident',
            'Share of all reviews in each group. Each group has its own denominator and uses the same 0 to 40 percent scale.')
    a+=t(19,32,'MAIN TOPIC',16,SLATE,700,spacing=1)+t(315,32,'ALL 673 REVIEWS',16,GREEN,700,spacing=1)+t(666,32,'8 ONE-STAR REVIEWS',16,RUST,700,spacing=1)
    for i,row in enumerate(r for r in reviews if r['dimension']=='topic'):
        y=67+44*i
        a+=t(19,y+6,row['label'],19,INK,500)
        for x,field,denom,col in [(315,'chain_count',673,GREEN),(666,'incident_count',8,RUST)]:
            count=int(row[field])
            a+=rect(x,y-8,166,16,'#ecefe9',3)
            if count:
                a+=rect(x,y-8,round(166*count/(denom*.40),2),16,col,3)
            a+=t(x+224,y+6,count,18,INK,700,'end')
            a+=t(x+302,y+6,f'{count/denom:.1%}',18,SLATE,400,'end')
    a+=line(19,311,959,311)
    a+=t(19,337,'Bars show the share within each group on a common 0–40% scale. Each review has one primary topic.',17,SLATE)
    return save('review-topics',a)


observed = [r for r in days if r['actual_usd']]
assert len(observed)==11 and len(days)==14 and days[:11]==observed
for i,r in enumerate(days):
    assert r['day']==(date(2026,11,30)+timedelta(days=i)).isoformat()
    assert D(r['lower_80_usd'])<=D(r['forecast_usd'])<=D(r['upper_80_usd'])
outside=[r for r in observed if not D(r['lower_80_usd'])<=D(r['actual_usd'])<=D(r['upper_80_usd'])]
assert len(outside)==1 and outside[0]['day']=='2026-12-07'
miss=D(outside[0]['lower_80_usd'])-D(outside[0]['actual_usd'])
assert miss==D('19.23')
mae=full['mae']
mape=full['mape']


def forecast():
    a=start(980,418,'Daily sales forecast and actual sales in USD',
            'The November 30 model produced a fourteen-day forecast. December 7 fell below the 80 percent prediction interval by 19 dollars and 23 cents.')
    x=lambda i: 79+i*66
    y=lambda dollars:round(360-(float(dollars)-6000)*.044,2)
    a+=line(26,28,56,28,GREEN,4)+dot(41,28,5,GREEN)+t(65,35,'Actual sales',18,INK,600)
    a+=line(226,28,264,28,'#716343',3,'7 5')+t(275,35,'Forecast',18)
    a+=rect(412,20,29,17,'#c3ddd4',2)+t(452,35,'80% prediction interval',18)
    a+=dot(733,28,7,RUST)+t(747,35,'Below interval',18)
    a+=rect(x(10)+33,55,190,305,'#f3f1ea')
    for val in range(6000,12001,1000):
        a+=line(76,y(val),951,y(val),'#dce3dc',1.2)+t(62,y(val)+6,f'${val//1000}k',17,SLATE,400,'end')
    a+=t(867,78,'Forecast only',16,SLATE,600,'middle')
    pts=lambda key,rows:[f'{x(i)},{y(r[key])}' for i,r in enumerate(rows)]
    band=pts('lower_80_usd',days)+pts('upper_80_usd',days)[::-1]
    a+='<polygon points="'+' '.join(band)+'" fill="#bedfd5" fill-opacity=".83"/>'
    for key,rows,col,stroke,dash in [('forecast_usd',days,'#716343',3,'7 5'),('actual_usd',observed,GREEN,3.5,'none')]:
        a+='<polyline points="'+' '.join(pts(key,rows))+f'" fill="none" stroke="{col}" stroke-width="{stroke}" stroke-dasharray="{dash}" stroke-linejoin="round"/>'
    for i,r in enumerate(days):
        a+=t(x(i),391,'Nov 30' if i==0 else ('Dec 1' if i==1 else i),16.5,SLATE,400,'middle')
        if i<len(observed):
            a+=dot(x(i),y(r['actual_usd']),7 if r in outside else 5.8,RUST if r in outside else GREEN)
    a+=line(x(7),y(observed[7]['actual_usd'])+10,x(7),239,RUST,1.7)
    a+=t(x(7)+14,229,'Dec 7',17,RUST,700)+t(x(7)+14,251,'$19.23 below range',17,RUST)
    return save('forecast',a)


def result():
    html=(ROOT/'tools'/'template.html').read_text(encoding='utf-8')
    elements={'sales':sales_chart(),'windows':json.dumps([{'time':r['dec_3_2026_et'],'count':int(r['one_star_reviews_cumulative'])} for r in incident if r['stage']=='Reconstructed check']),
              'posrows':''.join(f'<tr><td>{escape(name)}</td><td>{n:,}</td><td>${sales:,.2f}</td><td>${avg:.2f}</td></tr>' for name,(n,sales,avg) in [*sources.items(),('All systems', overall)]),
              'nextmae':f'{next_days["mae"]:.2f}', 'nextmape':f'{next_days["mape"]:.2%}',
              'sumabs':f'{full["absolute"]:,.2f}', 'net':f'{full["net"]:,.2f}',
              'ugains':str(paired['unique_revised_matches']), 'ustart':str(paired['unique_initial_matches']),
              'architecture':architecture(),'timeline':timeline(),'compare':compare(),'forecast':forecast(),
              'reviews':json.dumps(reviews),'days':json.dumps(days),'mae':f'{mae:.2f}','mape':f'{mape:.2%}'}
    for tag,value in elements.items():
        html=html.replace('@@'+tag+'@@',value)
    assert '@@' not in html
    (ROOT/'index.html').write_text(html,encoding='utf-8')
    print(f'Cross-checks passed. MAE ${mae:.2f}, MAPE {mape:.2%}. Wrote index.html and five SVG figures.')


if __name__=='__main__':
    result()
