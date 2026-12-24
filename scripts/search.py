"""IEEE metadata search, no third-party dependencies."""
from pathlib import Path
import argparse, json, os, subprocess, sys, urllib.parse, html

p = argparse.ArgumentParser()
p.add_argument('query')
p.add_argument('--field', choices=['querytext','doi','article_number','article_title'], default='querytext')
p.add_argument('--limit', type=int, default=10)
p.add_argument('--start', type=int, default=1)
p.add_argument('--oa', action='store_true')
a = p.parse_args()
if not 1 <= a.limit <= 100 or a.start < 1:
    p.error('limit 1–100, start >= 1')
key = os.getenv('IEEE_API_KEY')
if not key:
    try:
        key = (Path(__file__).resolve().parents[1] / '.ieee-api-key').read_text().strip()
    except FileNotFoundError:
        pass
if not key and sys.platform == 'darwin':
    key = subprocess.run(['/usr/bin/security','find-generic-password','-s','codex.ieee-xplore','-a','metadata','-w'], capture_output=True,text=True).stdout.strip()
if not key:
    sys.exit('缺少 IEEE_API_KEY，请使用 IEEE Xplore 网页检索。')
params = {a.field:a.query, 'apikey':key,'format':'json','max_records':a.limit,'start_record':a.start}
if a.oa:
    params['open_access']='true'
url='https://ieeexploreapi.ieee.org/api/v1/search/articles?'+urllib.parse.urlencode(params)
r=subprocess.run(['curl','-q','-s','--max-time','40','-w','\n%{http_code}','-K','-'],
                 input='url = "'+url+'"\n',capture_output=True,text=True)
body,_,status=r.stdout.rpartition('\n')
if r.returncode or status!='200':
    sys.exit('IEEE 请求失败 HTTP '+status+' curl '+str(r.returncode))
try:
    data=json.loads(body)
    fields='article_number title publication_title publication_year doi abstract access_type html_url pdf_url'.split()
    rows=[]
    for item in data.get('articles',[]):
        row={f:html.unescape(str(item[f])) for f in fields if f in item}
        row['authors']=[x.get('full_name') for x in item.get('authors',{}).get('authors',[])]
        rows.append(row)
    print(json.dumps(dict(total=data['total_records'],articles=rows),ensure_ascii=False,indent=2).replace(key,'***'))
except (ValueError,KeyError,TypeError,AttributeError):
    sys.exit('IEEE 未返回预期的元数据。')
