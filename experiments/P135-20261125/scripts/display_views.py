"""Only display fields vary; no references, labels or candidate filtering."""
import re
from views import render_views
from common import digest
ARMS=('SF','P0','G0','P0G0')
def transform(text,arm):
 assert arm in ARMS
 out=[]
 for line in text.split('\n'):
  if arm in ('P0','P0G0') and (re.match(r'^C[123] \| ',line) or line.startswith('Alan kanıtı: ')):
   line=re.sub(r' \(C[123]:[0-9]+-[0-9]+\)','',line)
  if arm in ('G0','P0G0') and line.startswith('Alan kanıtı: '):
   line=re.sub(r'; G0_kök=(?:tek|çoklu|uygulanmaz)','',line)
  out.append(line)
 return '\n'.join(out)
def render_display_views(context_text,question,choices,query,routing,context_view):
 x=render_views(context_text,question,choices,query,routing,context_view);sf=x['prompts']['SF']
 x['prompts']={a:transform(sf,a) for a in ARMS}
 x['field_lines']={a:next(s for s in p.split('\n') if s.startswith('Alan kanıtı: ')) for a,p in x['prompts'].items()}
 x['body_sha256']={a:digest(p.split('\n',1)[1]) for a,p in x['prompts'].items()}
 return x
