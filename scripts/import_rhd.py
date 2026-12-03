from pathlib import Path
import argparse, sqlite3, json, re, hashlib, unicodedata
import pymupdf as fitz
p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=Path('.'));p.add_argument('--output',type=Path,default=Path('.'));a=p.parse_args()
root=a.output
for folder in ['database','reports','public/covers']: (root/folder).mkdir(parents=True,exist_ok=True)
files=[]
for n in range(1,3):
 matches=[f for f in a.source.glob('*.pdf') if re.match(rf'Ruhumuzun Heykelini Dikerken-{n}(?: |-(?!\d))',f.name,re.I)]
 if len(matches)!=1: raise SystemExit(f'Cilt {n}: tek PDF gerekli: {matches}')
 files.append(matches[0])
tmp=root/'database/ruhumuzun-heykelini-dikerken.tmp.sqlite';tmp.unlink(missing_ok=True)
c=sqlite3.connect(tmp);c.executescript('''CREATE TABLE books(id INTEGER PRIMARY KEY,filename TEXT,pages INTEGER,sha256 TEXT); CREATE TABLE pages(book_id INTEGER,pdf_page INTEGER,printed_page INTEGER,raw_text TEXT,clean_text TEXT,PRIMARY KEY(book_id,pdf_page)); CREATE TABLE sections(id TEXT PRIMARY KEY,book_id INTEGER,level INTEGER,title TEXT,start_page INTEGER,end_page INTEGER,parent_id TEXT,kind TEXT,body TEXT);''')
def norm(s):return ''.join(x for x in unicodedata.normalize('NFKD',s.lower().replace('ı','i')) if x.isalnum() and not unicodedata.combining(x))
report=[]
for n,f in enumerate(files,1):
 with fitz.open(f) as d:
  toc=d.get_toc();c.execute('INSERT INTO books VALUES(?,?,?,?)',(n,f.name,len(d),hashlib.sha256(f.read_bytes()).hexdigest()));texts=[]
  for i,page in enumerate(d,1):
   raw=page.get_text();t='\n'.join(x for x in raw.splitlines() if '____' not in x and not re.search(r'\.{8,}',x)).strip();texts.append(t);c.execute('INSERT INTO pages VALUES(?,?,?,?,?)',(n,i,i-1 if n<9 else None,raw,t))
  d[0].get_pixmap(matrix=fitz.Matrix(1.2,1.2),alpha=False).save(root/f'public/covers/{n}.png')
  entries=[];chapter=None;article=None;stack={};counts={};issues=[]
  for j,(level,title,start) in enumerate(toc):
   title=' '.join(title.split());k=norm(title);sid=f'ruhumuzun-heykelini-dikerken-{n}-{j+1:03}';parent=None
   if j==0 or k=='icindekiler':kind='front'
   elif k.startswith('takdim'):kind='preface'
   elif k.startswith('karmaindeks'):kind='index'
   elif level==1:kind='article';article=sid
   else:kind='subsection';parent=article
   entries.append((sid,level,title,start,parent,kind))
  boundaries=[e for e in entries if e[5] in ('article','preface','chapter','division','index')]
  for sid,level,title,start,parent,kind in entries:
   end=next((e[3]-1 for e in boundaries if e[3]>start),len(d)) if kind in ('article','preface') else start
   body='\n\n'.join(texts[start-1:end]) if kind in ('article','preface') else ''
   if kind=='article' and norm(title) not in norm(texts[start-1]):issues.append({'id':sid,'title':title,'page':start,'issue':'heading_not_exactly_matched'})
   c.execute('INSERT INTO sections VALUES(?,?,?,?,?,?,?,?,?)',(sid,n,level,title,start,end,parent,kind,body));counts[kind]=counts.get(kind,0)+1
  report.append({'volume':n,'pages':len(d),'bookmarks':len(toc),'types':counts,'empty_pages':sum(not t for t in texts),'review':issues,'same_page_articles':len([e for e in entries if e[5]=='article'])-len(set(e[3] for e in entries if e[5]=='article'))})
 c.commit()
assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok';c.close();tmp.replace(root/'database/ruhumuzun-heykelini-dikerken.sqlite')
(root/'reports/import-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps([{k:v for k,v in r.items() if k!='review'}|{'review_count':len(r['review'])} for r in report],ensure_ascii=False,indent=2))
