"""One page per requested provider. Keep credentials out of URLs in logs."""
import argparse, json, os, re, subprocess, sys
from pathlib import Path
from urllib.parse import urlencode, urlsplit

HERE = Path(__file__).resolve().parent

def scholar(a):
    key = os.getenv('SERPAPI_KEY') or (HERE.parent / '.serpapi-key').read_text().strip()
    if not key:
        raise RuntimeError('Missing SerpApi key')
    params = dict(engine='google_scholar', q=a.query, api_key=key,
                  num=a.limit, start=a.start-1, hl='en')
    url = 'https://serpapi.com/search.json?' + urlencode(params)
    r = subprocess.run(['curl','-q','-s','--max-time','45','-w','\n%{http_code}','-K','-'],
                       input='url = "'+url+'"\n', text=True, capture_output=True)
    body, _, status = r.stdout.rpartition('\n')
    if r.returncode or status != '200':
        raise RuntimeError('HTTP '+status+' curl '+str(r.returncode))
    data = json.loads(body.replace(key,'***'))
    if data.get('search_metadata',{}).get('status') != 'Success' or data.get('error'):
        raise RuntimeError('Scholar search failed')
    rows = []
    for item in data.get('organic_results',[]):
        link = item.get('link','')
        pub = item.get('publication_info',{})
        row = dict(title=item['title'], scholar_link=link, snippet=item.get('snippet'),
                   publication_summary=pub.get('summary'),
                   scholar_authors=[x.get('name') for x in pub.get('authors',[])],
                   cited_by=item.get('inline_links',{}).get('cited_by',{}).get('total'),
                   pdf_candidates=[x['link'] for x in item.get('resources',[])
                                   if x.get('file_format')=='PDF' and x.get('link')])
        u = urlsplit(link)
        if u.hostname == 'ieeexplore.ieee.org':
            m = re.search(r'/document/(\d+)',u.path)
            if m:
                row['article_number'] = m[1]
        elif u.hostname in ('doi.org','dx.doi.org'):
            row['doi'] = u.path.lstrip('/')
        rows.append(row)
    return rows

def ieee(a):
    r = subprocess.run([sys.executable,str(HERE/'search.py'),'--limit',str(a.limit),
                        '--start',str(a.start),'--',a.query],capture_output=True,text=True)
    if r.returncode:
        status = re.search(r'HTTP \d+',r.stderr)
        raise RuntimeError(status[0] if status else 'IEEE search failed')
    return json.loads(r.stdout)['articles']

def same(x,y):
    for field in ('doi','article_number'):
        if x.get(field) and y.get(field):
            return x[field].casefold() == y[field].casefold()
    return False

def main():
    p = argparse.ArgumentParser()
    p.add_argument('query')
    p.add_argument('--source',choices=['both','scholar','ieee'],default='scholar')
    p.add_argument('--limit',type=int,default=10)
    p.add_argument('--start',type=int,default=1)
    a = p.parse_args()
    if not 1 <= a.limit <= 20 or a.start < 1:
        p.error('limit 1–20 per source, start >= 1')
    rows, counts, errors = [], {}, {}
    for fn in (scholar,ieee):
        name = fn.__name__
        if a.source not in ('both',name):
            continue
        try:
            page = fn(a)
        except RuntimeError as e:
            errors[name] = str(e)
            continue
        except (OSError,ValueError,TypeError,KeyError,AttributeError):
            errors[name] = 'Check local credentials or response format'
            continue
        counts[name] = len(page)
        for item in page:
            old = next((x for x in rows if same(x,item)),None)
            if old is None:
                rows.append(dict(item,sources=[name]))
            else:
                old.update(item)
                if name not in old['sources']:
                    old['sources'].append(name)
    print(json.dumps(dict(counts=counts,errors=errors,articles=rows),ensure_ascii=False,indent=2))
    return 0 if counts else 1

if __name__ == '__main__':
    sys.exit(main())
