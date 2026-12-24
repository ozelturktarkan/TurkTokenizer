"""Only the first instruction line changes. No reference arguments accepted."""
from common import config,digest
from views import render_views
from shape import ARMS

def render_role_views(context_text,question,choices,query,routing,context_view):
 x=render_views(context_text,question,choices,query,routing,context_view)
 old,body=x['prompts']['SF'].split('\n',1);arms=config()['arms']
 assert old==arms['SF']['instruction']
 x['prompts']={a:arms[a]['instruction']+'\n'+body for a in ARMS}
 x['body_sha256']=digest(body)
 return x