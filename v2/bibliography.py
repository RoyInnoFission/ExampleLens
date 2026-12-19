"""Bounded, single-reviewer bibliographic screen. Store metadata and decisions only."""
import urllib.request,urllib.parse,json,time,csv,re,html
from pathlib import Path
QUERIES=('API behaviour example generation software testing',
         'software test amplification mutation Python',
         'mutation driven test generation oracles',
         'distinguishing input differential software testing',
         'test suite reduction minimization software testing',
         'API parameter mutation testing data science Python')
def run():
    docs={}
    for i,q in enumerate(QUERIES,1):
        params=urllib.parse.urlencode({'query.bibliographic':q,'rows':40,
             'filter':'from-pub-date:1990-01-01,until-pub-date:2026-06-30',
             'select':'DOI,title,issued,type'})
        req=urllib.request.Request('https://api.crossref.org/works?'+params,
                                   headers={'User-Agent':'ExampleLensStudy/2.0 (bibliographic screening)'})
        with urllib.request.urlopen(req,timeout=45) as response:
            items=json.load(response)['message']['items']
        for rank,d in enumerate(items,1):
            doi=d['DOI'].lower()
            if doi in docs:
                docs[doi][-1]+=f' Q{i}.{rank}'
                continue
            title=html.unescape(re.sub('<[^>]+>', '',(d.get('title') or [''])[0])).strip()
            typ=d['type']
            if typ not in ('journal-article','proceedings-article'):decision='other venue type'
            elif not re.search(r'\b(api[s]?|software|test\w*|mutant\w*|python|program\w*)\b',title,re.I):decision='outside title scope'
            elif not re.search(r'amplif|mutat|oracl|differential|distinguish|reduc|minimi|generat|synthesi|parameter|exampl',title,re.I):decision='no method in title'
            else:decision='screen'
            docs[doi]=[doi,title,typ,d['issued']['date-parts'][0][0],decision,f'Q{i}.{rank}']
        print(i,len(items),flush=True)
        time.sleep(1)
    with Path('results/crossref.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(['doi','title','type','year','filter','query_rank'])
        w.writerows(docs.values())
if __name__=='__main__':run()
