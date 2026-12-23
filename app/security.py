import hashlib,hmac,json,time
from urllib.parse import parse_qsl
from fastapi import Header,HTTPException
from .config import settings
def telegram_user(authorization:str=Header(default='')):
 if not authorization.startswith('tma ') or not settings.bot_token: raise HTTPException(401,'Open from Telegram Mini App')
 try:
  v=dict(parse_qsl(authorization[4:],keep_blank_values=True)); supplied=v.pop('hash'); ts=int(v.get('auth_date','0'))
  if abs(time.time()-ts)>86400: raise ValueError('Expired session')
  check='\n'.join(f'{k}={val}' for k,val in sorted(v.items()))
  secret=hmac.new(b'WebAppData',settings.bot_token.encode(),hashlib.sha256).digest()
  expected=hmac.new(secret,check.encode(),hashlib.sha256).hexdigest()
  if not hmac.compare_digest(expected,supplied): raise ValueError('Invalid signature')
  return int(json.loads(v['user'])['id'])
 except Exception as e: raise HTTPException(401,'Invalid Telegram session: '+str(e))
