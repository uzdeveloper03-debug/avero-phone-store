import asyncio,logging
from contextlib import asynccontextmanager
from datetime import date,datetime,timedelta
from pathlib import Path
import re,json,hmac
from fastapi import FastAPI,Depends,HTTPException,UploadFile,File,Response,Request,Header
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from sqlalchemy import select,or_,and_,desc,text,func,String
from aiogram import Bot,Dispatcher
from aiogram.filters import CommandStart,Command
from aiogram.types import Message as TMessage,CallbackQuery,ReplyKeyboardMarkup,KeyboardButton,WebAppInfo,BotCommand,MenuButtonDefault,InlineKeyboardMarkup,InlineKeyboardButton,Update,ChatJoinRequest
from .config import settings
from .db import Base,engine,get_db
from .models import Profile,Like,Pass,Match,Message,Report,Block,LanguagePreference,Photo,PendingPhoto,CallSignal
from .security import telegram_user
logging.basicConfig(level=logging.INFO);log=logging.getLogger('tanishuv')
@asynccontextmanager
async def lifespan(app):
 Base.metadata.create_all(engine)
 with engine.begin() as conn:
  conn.execute(text('ALTER TABLE profiles ALTER COLUMN telegram_id TYPE BIGINT'))
  conn.execute(text('ALTER TABLE profile_photos ADD COLUMN IF NOT EXISTS is_primary BOOLEAN NOT NULL DEFAULT FALSE'))
  conn.execute(text('ALTER TABLE profiles ADD COLUMN IF NOT EXISTS is_virtual BOOLEAN NOT NULL DEFAULT FALSE'))
  conn.execute(text("ALTER TABLE profiles ADD COLUMN IF NOT EXISTS persona_style VARCHAR(24) NOT NULL DEFAULT ''"))
  conn.execute(text("ALTER TABLE profiles ADD COLUMN IF NOT EXISTS virtual_photo_url VARCHAR(300) NOT NULL DEFAULT ''"))
  conn.execute(text('UPDATE profile_photos SET is_primary=TRUE WHERE id IN (SELECT MIN(id) FROM profile_photos GROUP BY profile_id) AND profile_id NOT IN (SELECT profile_id FROM profile_photos WHERE is_primary=TRUE)'))
  conn.execute(text('''DELETE FROM call_signals WHERE match_id IN (SELECT m.id FROM matches m JOIN profiles p ON p.id IN (m.user1_id,m.user2_id) WHERE p.is_virtual=TRUE) OR sender_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE) OR recipient_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE)'''))
  conn.execute(text('''DELETE FROM messages WHERE match_id IN (SELECT m.id FROM matches m JOIN profiles p ON p.id IN (m.user1_id,m.user2_id) WHERE p.is_virtual=TRUE) OR sender_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE)'''))
  conn.execute(text('''DELETE FROM matches WHERE user1_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE) OR user2_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE)'''))
  conn.execute(text('''DELETE FROM likes WHERE from_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE) OR to_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE)'''))
  conn.execute(text('''DELETE FROM passes WHERE from_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE) OR to_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE)'''))
  conn.execute(text('''DELETE FROM reports WHERE reporter_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE) OR target_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE)'''))
  conn.execute(text('''DELETE FROM blocks WHERE blocker_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE) OR blocked_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE)'''))
  conn.execute(text('''DELETE FROM profile_photos WHERE profile_id IN (SELECT id FROM profiles WHERE is_virtual=TRUE)'''))
  conn.execute(text('DELETE FROM profiles WHERE is_virtual=TRUE'))
  conn.execute(text('CREATE TABLE IF NOT EXISTS app_settings (key VARCHAR(80) PRIMARY KEY, value TEXT NOT NULL)'))
  conn.execute(text('CREATE TABLE IF NOT EXISTS user_activity (telegram_id BIGINT PRIMARY KEY, first_seen_at TIMESTAMP NOT NULL DEFAULT NOW(), last_active_at TIMESTAMP NOT NULL DEFAULT NOW())'))
  conn.execute(text('CREATE TABLE IF NOT EXISTS club_join_requests (telegram_id BIGINT NOT NULL, chat_id BIGINT NOT NULL, requested_at TIMESTAMP NOT NULL DEFAULT NOW(), PRIMARY KEY (telegram_id, chat_id))'))
  conn.execute(text('ALTER TABLE profiles ADD COLUMN IF NOT EXISTS is_blocked BOOLEAN NOT NULL DEFAULT FALSE'))
  conn.execute(text('ALTER TABLE profiles ADD COLUMN IF NOT EXISTS warning_count INTEGER NOT NULL DEFAULT 0'))
  conn.execute(text('CREATE TABLE IF NOT EXISTS moderation_actions (id SERIAL PRIMARY KEY, profile_id INTEGER NOT NULL REFERENCES profiles(id) ON DELETE CASCADE, report_id INTEGER REFERENCES reports(id) ON DELETE SET NULL, action VARCHAR(20) NOT NULL, note TEXT NOT NULL DEFAULT \'\', created_at TIMESTAMP NOT NULL DEFAULT NOW())'))
 bot=None; task=None; setup_task=None
 if settings.bot_token:
  bot=Bot(settings.bot_token); dp=Dispatcher(); app.state.bot=bot; app.state.dp=dp
  async def configure_bot():
   try:
    bot_info=await asyncio.wait_for(bot.get_me(),timeout=15)
    await asyncio.wait_for(bot.set_webhook(url=settings.webapp_url.rstrip('/')+'/telegram/webhook',secret_token=settings.webhook_secret,drop_pending_updates=False,allowed_updates=dp.resolve_used_update_types()),timeout=20)
    await asyncio.wait_for(bot.set_my_commands([BotCommand(command='start',description='Открыть приложение / Ilovani ochish'),BotCommand(command='help',description='Помощь / Yordam')]),timeout=15)
    await asyncio.wait_for(bot.set_chat_menu_button(menu_button=MenuButtonDefault()),timeout=15)
    await asyncio.wait_for(bot.set_my_description('Знакомства 18+ по всему Узбекистану. Создайте анкету, находите совпадения и общайтесь. / O‘zbekiston bo‘ylab 18+ tanishuvlar.'),timeout=15)
    await asyncio.wait_for(bot.set_my_short_description('Знакомства 18+ в Узбекистане | O‘zbekistonda 18+ tanishuv'),timeout=15)
    log.info('Telegram bot authenticated: @%s',bot_info.username)
   except Exception:
    log.exception('Telegram bot setup failed; web app remains available')
  setup_task=asyncio.create_task(configure_bot())
  @dp.chat_join_request()
  async def club_join_request(event:ChatJoinRequest):
   with engine.begin() as conn:
    conn.execute(text('INSERT INTO club_join_requests (telegram_id,chat_id,requested_at) VALUES (:uid,:cid,NOW()) ON CONFLICT (telegram_id,chat_id) DO UPDATE SET requested_at=NOW()'),{'uid':event.from_user.id,'cid':event.chat.id})
   log.info('Private club join request received from Telegram user %s',event.from_user.id)
  @dp.message(CommandStart())
  async def start(m:TMessage):
   kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='💜 Отправить заявку в частный клуб',url='https://t.me/+MXfn8kN-AqtmOGVi')],[InlineKeyboardButton(text='✅ Проверить заявку',callback_data='club:check')]])
   await m.answer('Чтобы продолжить, отправьте заявку на вступление в частный клуб LOVEE. Принимать её вручную не нужно. После отправки нажмите «Проверить заявку».',reply_markup=kb)
  @dp.callback_query(lambda c: c.data=='club:check')
  async def check_club_request(c:CallbackQuery):
   with engine.connect() as conn:
    row=conn.execute(text('SELECT 1 FROM club_join_requests WHERE telegram_id=:uid LIMIT 1'),{'uid':c.from_user.id}).first()
   if not row:
    await c.answer('Заявка пока не найдена. Откройте ссылку, отправьте заявку и нажмите проверку ещё раз.',show_alert=True)
    return
   kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='🇷🇺 Русский',callback_data='lang:ru')],[InlineKeyboardButton(text="🇺🇿 O‘zbekcha",callback_data='lang:uz')]])
   await c.message.answer('Заявка найдена! 💜\\nВыберите язык / Tilni tanlang:',reply_markup=kb)
   await c.answer('Заявка подтверждена')
  @dp.callback_query(lambda c: bool(c.data and c.data.startswith('lang:')))
  async def choose_language(c:CallbackQuery):
   language=c.data.split(':',1)[1]
   if language not in ('ru','uz'):
    await c.answer('Invalid language',show_alert=True);return
   from .db import SessionLocal
   db=SessionLocal()
   try:
    pref=db.get(LanguagePreference,c.from_user.id)
    if not pref: pref=LanguagePreference(telegram_id=c.from_user.id,language=language);db.add(pref)
    else: pref.language=language
    db.commit()
   finally: db.close()
   ru=language=='ru'
   kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Открыть LOVEE 💜' if ru else 'LOVEEni ochish 💜',web_app=WebAppInfo(url=settings.webapp_url.rstrip('/')+('&' if '?' in settings.webapp_url else '?')+'v=20261226-privateclub1'))],[InlineKeyboardButton(text='💜 Частный клуб LOVEE' if ru else '💜 LOVEE yopiq klubi',url='https://t.me/+MXfn8kN-AqtmOGVi')]])
   from .db import engine
   with engine.connect() as conn:
    row=conn.execute(text("SELECT value FROM app_settings WHERE key='welcome_photo_file_id'")).first()
   if row and row[0]:
    await c.message.answer_photo(photo=row[0],reply_markup=kb)
   else:
    await c.message.answer('\u2060',reply_markup=kb)
   await c.answer()
  welcome_upload_waiting=set()
  @dp.message(Command('setwelcomephoto'))
  async def set_welcome_photo(m:TMessage):
   parts=(m.text or '').split(maxsplit=1)
   supplied=parts[1].strip() if len(parts)>1 else ''
   if not settings.welcome_upload_key or not hmac.compare_digest(supplied,settings.welcome_upload_key):
    await m.answer('Неверный ключ загрузки.')
    return
   welcome_upload_waiting.add(m.from_user.id)
   await m.answer('Отправьте следующим сообщением фото для приветствия LOVEE. Отправьте именно как фото.')
  @dp.message(lambda m: bool(m.photo) and m.from_user and m.from_user.id in welcome_upload_waiting)
  async def receive_welcome_photo(m:TMessage):
   file_id=m.photo[-1].file_id
   from .db import engine
   with engine.begin() as conn:
    conn.execute(text("INSERT INTO app_settings (key,value) VALUES ('welcome_photo_file_id',:v) ON CONFLICT (key) DO UPDATE SET value=EXCLUDED.value"),{'v':file_id})
   welcome_upload_waiting.discard(m.from_user.id)
   await m.answer('Фото получено и сохранено. Можно подключать его к приветствию LOVEE.')
  @dp.message(Command('help'))
  async def help_command(m:TMessage):
   await m.answer('Помощь: нажмите «Открыть Tanishuv 💜», чтобы создать анкету и начать знакомиться. Сервис доступен только 18+.\n\nYordam: anketa yaratish va tanishishni boshlash uchun «Открыть Tanishuv 💜» tugmasini bosing. Faqat 18+.')
  task=None
 else: log.warning('BOT_TOKEN empty: bot disabled')
 yield
 if bot:
  if setup_task: setup_task.cancel()
  if task:
   task.cancel()
   try: await task
   except asyncio.CancelledError: pass
  await bot.session.close()
app=FastAPI(title='Tanishuv',lifespan=lifespan)
ADMIN_TELEGRAM_ID=8439040735
@app.middleware('http')
async def track_authenticated_activity(request:Request,call_next):
 response=await call_next(request)
 if request.url.path.startswith('/api/'):
  try:
   uid=telegram_user(request.headers.get('authorization',''))
   with engine.begin() as conn:
    conn.execute(text('INSERT INTO user_activity (telegram_id,first_seen_at,last_active_at) VALUES (:uid,NOW(),NOW()) ON CONFLICT (telegram_id) DO UPDATE SET last_active_at=NOW()'),{'uid':uid})
  except Exception:
   pass
 return response
@app.post('/telegram/webhook')
async def telegram_webhook(request:Request,x_telegram_bot_api_secret_token:str=Header(default='')):
 bot=request.app.state.bot; dp=request.app.state.dp
 if not bot or not settings.webhook_secret: raise HTTPException(503,'Bot webhook is not configured')
 if not hmac.compare_digest(x_telegram_bot_api_secret_token,settings.webhook_secret): raise HTTPException(403,'Invalid webhook secret')
 update=Update.model_validate(await request.json(),context={'bot':bot})
 await dp.feed_update(bot,update)
 return {'ok':True}
static=Path(__file__).resolve().parent.parent/'web';app.mount('/assets',StaticFiles(directory=static),name='assets')
@app.get('/')
def home(): return FileResponse(static/'index.html',headers={'Cache-Control':'no-store, no-cache, must-revalidate, max-age=0','Pragma':'no-cache'})
@app.get('/health')
def health(): return {'status':'ok','service':'tanishuv-app','bot_configured':bool(settings.bot_token)}
class ProfileIn(BaseModel):
 name:str=Field(min_length=2,max_length=40);birth_date:date;gender:str;looking_for:str;city:str=Field(min_length=2,max_length=60);bio:str=Field(default='',max_length=500);interests:list[str]=Field(default_factory=list,max_length=15);photos:list[str]=Field(default_factory=list,max_length=5)
class Target(BaseModel): target_id:int
class MessageIn(BaseModel): body:str=Field(min_length=1,max_length=2000)
class ReportIn(BaseModel): target_id:int;reason:str=Field(min_length=3,max_length=500)
def me(db,uid):
 p=db.scalar(select(Profile).where(Profile.telegram_id==uid))
 if not p: raise HTTPException(404,'Сначала создайте анкету')
 if p.is_blocked: raise HTTPException(403,'Ваш аккаунт заблокирован администрацией LOVEE')
 return p
def has_link(value):
 return bool(re.search(r'(?i)(https?://|www\.|t\.me/|telegram\.me/|\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b|\b(?:\d{1,3}\.){3}\d{1,3}\b)',value or ''))
def age(b):
 n=date.today().year-b.year-((date.today().month,date.today().day)<(b.month,b.day))
 if n<18: raise HTTPException(403,'Только 18+');
 if n>100: raise HTTPException(400,'Проверьте дату рождения')
 return n
def view(p,db): return {'id':p.id,'name':p.name,'age':age(p.birth_date),'birth_date':p.birth_date.isoformat(),'gender':p.gender,'city':p.city,'bio':p.bio,'interests':p.interests.split(',') if p.interests else [],'is_virtual':bool(p.is_virtual),'photos':([p.virtual_photo_url] if p.is_virtual and p.virtual_photo_url else ['/api/photos/'+str(x.id) for x in db.scalars(select(Photo).where(Photo.profile_id==p.id).order_by(Photo.is_primary.desc(),Photo.id)).all()])}
@app.get('/api/me')
def get_me(uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=db.scalar(select(Profile).where(Profile.telegram_id==uid));pref=db.get(LanguagePreference,uid);return {'profile':view(p,db) if p else None,'language':pref.language if pref else 'ru'}
@app.post('/api/language')
def set_language(d:dict,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 language=d.get('language')
 if language not in ('ru','uz'): raise HTTPException(400,'Invalid language')
 pref=db.get(LanguagePreference,uid)
 if not pref: pref=LanguagePreference(telegram_id=uid,language=language);db.add(pref)
 else: pref.language=language
 db.commit();return {'language':language}
@app.post('/api/profile')
def save(d:ProfileIn,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 age(d.birth_date)
 if d.gender not in ('male','female') or d.looking_for not in ('male','female','any'): raise HTTPException(400,'Неверные настройки пола')
 if any(has_link(x) for x in [d.name,d.city,d.bio,*d.interests,*d.photos]): raise HTTPException(400,'Ссылки запрещены в анкете')
 p=db.scalar(select(Profile).where(Profile.telegram_id==uid))
 if not p: p=Profile(telegram_id=uid,name=d.name,birth_date=d.birth_date,gender=d.gender,looking_for=d.looking_for,city=d.city);db.add(p)
 p.name=d.name.strip();p.birth_date=d.birth_date;p.gender=d.gender;p.looking_for=d.looking_for;p.city=d.city.strip();p.bio=d.bio.strip();p.interests=','.join(x.strip()[:30] for x in d.interests if x.strip())[:500];p.photos='';p.active=True;db.flush()
 pending=db.scalars(select(PendingPhoto).where(PendingPhoto.telegram_id==uid).order_by(PendingPhoto.id)).all()
 existing=db.scalar(select(Photo).where(Photo.profile_id==p.id))
 for item in pending:
  db.add(Photo(profile_id=p.id,mime_type=item.mime_type,data=item.data,is_primary=(not existing and item.id==pending[0].id)))
  db.delete(item)
 db.commit();return {'ok':True,'profile':view(p,db)}
@app.get('/api/discover')
def discover(uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid);excluded={p.id}|{x[0] for x in db.query(Like.to_id).filter_by(from_id=p.id).all()}|{x[0] for x in db.query(Pass.to_id).filter_by(from_id=p.id).all()}|{x[0] for x in db.query(Block.blocked_id).filter_by(blocker_id=p.id).all()}|{x[0] for x in db.query(Block.blocker_id).filter_by(blocked_id=p.id).all()}
 q=select(Profile).where(Profile.active.is_(True),Profile.is_blocked.is_(False),Profile.is_virtual.is_(False),Profile.id.not_in(excluded))
 if p.looking_for!='any':q=q.where(Profile.gender==p.looking_for)
 q=q.where(or_(Profile.looking_for=='any',Profile.looking_for==p.gender));x=db.scalar(q.order_by(desc(Profile.created_at),desc(Profile.id)).limit(1));return {'profile':view(x,db) if x else None}
@app.get('/api/profiles/{profile_id}')
def public_profile(profile_id:int,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 viewer=me(db,uid);p=db.get(Profile,profile_id)
 if not p or not p.active: raise HTTPException(404,'Анкета недоступна')
 if p.id!=viewer.id and db.scalar(select(Block).where(or_(and_(Block.blocker_id==viewer.id,Block.blocked_id==p.id),and_(Block.blocker_id==p.id,Block.blocked_id==viewer.id)))): raise HTTPException(404,'Анкета недоступна')
 return {'profile':view(p,db)}

async def send_bot_notice(request:Request,db:Session,telegram_id:int,ru_text:str,uz_text:str):
 bot=getattr(request.app.state,'bot',None)
 if not bot:return
 pref=db.get(LanguagePreference,telegram_id)
 language=pref.language if pref and pref.language in ('ru','uz') else 'ru'
 text_to_send=ru_text if language=='ru' else uz_text
 label='Открыть LOVEE 💜' if language=='ru' else 'LOVEEni ochish 💜'
 url=settings.webapp_url.rstrip('/')+('&' if '?' in settings.webapp_url else '?')+'v=20261226-notifications1'
 keyboard=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=label,web_app=WebAppInfo(url=url))]])
 try:
  await bot.send_message(telegram_id,text_to_send,reply_markup=keyboard)
 except Exception:
  log.exception('Could not send LOVEE notification to Telegram user %s',telegram_id)

@app.post('/api/like')
async def like(d:Target,request:Request,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid);x=db.get(Profile,d.target_id)
 if not x or x.id==p.id or not x.active or x.is_blocked:raise HTTPException(404,'Анкета недоступна')
 if not db.scalar(select(Like).where(Like.from_id==p.id,Like.to_id==x.id)):db.add(Like(from_id=p.id,to_id=x.id));db.flush()
 mutual=db.scalar(select(Like).where(Like.from_id==x.id,Like.to_id==p.id));matched=False
 if mutual:
  a,b=sorted((p.id,x.id));existing=db.scalar(select(Match).where(Match.user1_id==a,Match.user2_id==b))
  if not existing:
   match=Match(user1_id=a,user2_id=b);db.add(match);db.flush();matched=True
 db.commit()
 if matched:
  await send_bot_notice(request,db,p.telegram_id,
   f'💜 Взаимная симпатия!\nВы понравились друг другу с {x.name}. Самое время познакомиться ближе!',
   f'💜 O‘zaro yoqtirish!\nSiz {x.name} bilan bir-biringizga yoqdingiz. Endi yaqindan tanishing!')
  await send_bot_notice(request,db,x.telegram_id,
   f'💜 Взаимная симпатия!\nВы понравились друг другу с {p.name}. Самое время познакомиться ближе!',
   f'💜 O‘zaro yoqtirish!\nSiz {p.name} bilan bir-biringizga yoqdingiz. Endi yaqindan tanishing!')
 return {'matched':matched,'name':x.name,'is_virtual':bool(x.is_virtual)}
@app.post('/api/pass')
def skip(d:Target,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid)
 if not db.scalar(select(Pass).where(Pass.from_id==p.id,Pass.to_id==d.target_id)) and not db.scalar(select(Like).where(Like.from_id==p.id,Like.to_id==d.target_id)):db.add(Pass(from_id=p.id,to_id=d.target_id));db.commit()
 return {'ok':True}
def match_for(db,mid,p):
 m=db.get(Match,mid)
 if not m or p.id not in (m.user1_id,m.user2_id):raise HTTPException(404,'Чат не найден')
 other=m.user2_id if p.id==m.user1_id else m.user1_id
 if db.scalar(select(Block).where(or_(and_(Block.blocker_id==p.id,Block.blocked_id==other),and_(Block.blocker_id==other,Block.blocked_id==p.id)))):raise HTTPException(403,'Чат недоступен')
 return m
@app.get('/api/matches')
def matches(uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid);rows=db.scalars(select(Match).where(or_(Match.user1_id==p.id,Match.user2_id==p.id)).order_by(desc(Match.created_at))).all();out=[]
 for m in rows:
  x=db.get(Profile,m.user2_id if m.user1_id==p.id else m.user1_id)
  if x:out.append({'id':m.id,'profile':view(x,db)})
 return {'matches':out}
@app.get('/api/matches/{mid}/messages')
def get_messages(mid:int,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid);m=match_for(db,mid,p);other_id=m.user2_id if p.id==m.user1_id else m.user1_id;other=db.get(Profile,other_id);rows=db.scalars(select(Message).where(Message.match_id==mid).order_by(Message.id).limit(200)).all();return {'messages':[{'id':x.id,'mine':x.sender_id==p.id,'body':x.body} for x in rows]}
@app.post('/api/matches/{mid}/messages')
async def send(mid:int,d:MessageIn,request:Request,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid);m=match_for(db,mid,p);other_id=m.user2_id if p.id==m.user1_id else m.user1_id;other=db.get(Profile,other_id);body=d.body.strip()
 if not body:raise HTTPException(400,'Пустое сообщение')
 if has_link(body): raise HTTPException(400,'Отправка ссылок запрещена')
 recent=db.scalar(select(Message).where(Message.sender_id==p.id).order_by(desc(Message.id)).limit(1))
 if recent and (datetime.utcnow()-recent.created_at).total_seconds()<1:raise HTTPException(429,'Подождите секунду')
 db.add(Message(match_id=mid,sender_id=p.id,body=body))
 db.commit()
 if other and other.active and not other.is_blocked:
  await send_bot_notice(request,db,other.telegram_id,
   f'💬 У вас новое сообщение от {p.name}. Откройте LOVEE, чтобы прочитать и ответить.',
   f'💬 Sizga {p.name} dan yangi xabar keldi. O‘qish va javob berish uchun LOVEE’ni oching.')
 return {'ok':True}

@app.post('/api/profile/photos')
async def upload_photo(file:UploadFile=File(...),uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 allowed={'image/jpeg':(bytes([255,216,255]),'jpg'),'image/png':(bytes([137,80,78,71,13,10,26,10]),'png'),'image/webp':(b'RIFF','webp')}
 if file.content_type not in allowed: raise HTTPException(400,'Поддерживаются JPG, PNG и WEBP')
 data=await file.read(8*1024*1024+1)
 if len(data)>8*1024*1024: raise HTTPException(413,'Максимальный размер фото — 8 МБ')
 magic,_=allowed[file.content_type]
 if not data.startswith(magic): raise HTTPException(400,'Файл не похож на изображение')
 p=db.scalar(select(Profile).where(Profile.telegram_id==uid))
 if p:
  count=len(db.scalars(select(Photo).where(Photo.profile_id==p.id)).all())
  if count>=5: raise HTTPException(400,'Можно загрузить не более 5 фото')
  photo=Photo(profile_id=p.id,mime_type=file.content_type,data=data,is_primary=(count==0));db.add(photo);db.commit();db.refresh(photo)
  return {'id':photo.id,'url':'/api/photos/'+str(photo.id),'pending':False}
 count=len(db.scalars(select(PendingPhoto).where(PendingPhoto.telegram_id==uid)).all())
 if count>=5: raise HTTPException(400,'Можно загрузить не более 5 фото')
 photo=PendingPhoto(telegram_id=uid,mime_type=file.content_type,data=data);db.add(photo);db.commit();db.refresh(photo)
 return {'id':photo.id,'url':'/api/pending-photos/'+str(photo.id),'pending':True}
@app.get('/api/pending-photos/{photo_id}')
def get_pending_photo(photo_id:int,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 photo=db.scalar(select(PendingPhoto).where(PendingPhoto.id==photo_id,PendingPhoto.telegram_id==uid))
 if not photo: raise HTTPException(404,'Фото не найдено')
 return Response(content=photo.data,media_type=photo.mime_type)
@app.delete('/api/pending-photos/{photo_id}')
def delete_pending_photo(photo_id:int,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 photo=db.scalar(select(PendingPhoto).where(PendingPhoto.id==photo_id,PendingPhoto.telegram_id==uid))
 if not photo: raise HTTPException(404,'Фото не найдено')
 db.delete(photo);db.commit();return {'ok':True}
@app.post('/api/profile/photos/{photo_id}/main')
def set_main_photo(photo_id:int,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid);photo=db.get(Photo,photo_id)
 if not photo or photo.profile_id!=p.id: raise HTTPException(404,'Фото не найдено')
 db.query(Photo).filter(Photo.profile_id==p.id).update({Photo.is_primary:False},synchronize_session=False)
 photo.is_primary=True;db.commit();return {'ok':True}

@app.get('/api/photos/{photo_id}')
def get_photo(photo_id:int,db:Session=Depends(get_db)):
 photo=db.get(Photo,photo_id)
 if not photo: raise HTTPException(404,'Фото не найдено')
 return Response(content=photo.data,media_type=photo.mime_type,headers={'Cache-Control':'public, max-age=86400'})
@app.delete('/api/profile/photos/{photo_id}')
def delete_photo(photo_id:int,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=db.scalar(select(Profile).where(Profile.telegram_id==uid))
 if p:
  photo=db.get(Photo,photo_id)
  if photo and photo.profile_id==p.id:
   was_main=photo.is_primary;db.delete(photo);db.flush()
   if was_main:
    next_photo=db.scalar(select(Photo).where(Photo.profile_id==p.id).order_by(Photo.id).limit(1))
    if next_photo: next_photo.is_primary=True
   db.commit();return {'ok':True}
 pending=db.scalar(select(PendingPhoto).where(PendingPhoto.id==photo_id,PendingPhoto.telegram_id==uid))
 if pending: db.delete(pending);db.commit();return {'ok':True}
 raise HTTPException(404,'Фото не найдено')
@app.post('/api/matches/{mid}/signals')
def send_signal(mid:int,d:dict,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid);m=match_for(db,mid,p);kind=d.get('kind');payload=d.get('payload',{})
 if kind not in ('offer','answer','ice','hangup'): raise HTTPException(400,'Неверный тип сигнала')
 if kind=='offer': db.query(CallSignal).filter(CallSignal.match_id==mid).delete(synchronize_session=False)
 raw=json.dumps(payload,separators=(',',':'))
 if len(raw)>30000: raise HTTPException(413,'Слишком большой сигнал')
 recipient=m.user2_id if p.id==m.user1_id else m.user1_id
 db.add(CallSignal(match_id=mid,sender_id=p.id,recipient_id=recipient,kind=kind,payload=raw));db.commit();return {'ok':True}
@app.get('/api/matches/{mid}/signals')
def get_signals(mid:int,after:int=0,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid);match_for(db,mid,p)
 rows=db.scalars(select(CallSignal).where(CallSignal.match_id==mid,CallSignal.recipient_id==p.id,CallSignal.id>after).order_by(CallSignal.id).limit(100)).all()
 return {'signals':[{'id':x.id,'kind':x.kind,'payload':json.loads(x.payload)} for x in rows]}

@app.post('/api/report')
def report(d:ReportIn,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid)
 if d.target_id==p.id or not db.get(Profile,d.target_id):raise HTTPException(404,'Анкета не найдена')
 if has_link(d.reason): raise HTTPException(400,'Ссылки запрещены')
 db.add(Report(reporter_id=p.id,target_id=d.target_id,reason=d.reason.strip()));db.commit();return {'ok':True}
@app.post('/api/block')
def block(d:Target,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid)
 if not db.scalar(select(Block).where(Block.blocker_id==p.id,Block.blocked_id==d.target_id)):db.add(Block(blocker_id=p.id,blocked_id=d.target_id));db.commit()
 return {'ok':True}
@app.post('/api/pause')
def pause(uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid);p.active=not p.active;db.commit();return {'active':p.active}
@app.delete('/api/profile')
def delete(uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 p=me(db,uid)
 match_ids=[x[0] for x in db.query(Match.id).filter(or_(Match.user1_id==p.id,Match.user2_id==p.id)).all()]
 if match_ids:
  db.query(Message).filter(Message.match_id.in_(match_ids)).delete(synchronize_session=False)
  db.query(CallSignal).filter(CallSignal.match_id.in_(match_ids)).delete(synchronize_session=False)
 db.query(Photo).filter(Photo.profile_id==p.id).delete(synchronize_session=False)
 for model,cond in [(Message,Message.sender_id==p.id),(Report,or_(Report.reporter_id==p.id,Report.target_id==p.id)),(Like,or_(Like.from_id==p.id,Like.to_id==p.id)),(Pass,or_(Pass.from_id==p.id,Pass.to_id==p.id)),(Match,or_(Match.user1_id==p.id,Match.user2_id==p.id)),(Block,or_(Block.blocker_id==p.id,Block.blocked_id==p.id))]:db.query(model).filter(cond).delete(synchronize_session=False)
 db.delete(p);db.commit();return {'ok':True}


from sqlalchemy import Table,Column,BigInteger,DateTime,MetaData
UserActivity=Table('user_activity',MetaData(),Column('telegram_id',BigInteger,primary_key=True),Column('first_seen_at',DateTime),Column('last_active_at',DateTime))
def require_admin(uid:int):
 if uid!=ADMIN_TELEGRAM_ID: raise HTTPException(403,'Доступ запрещён')

@app.get('/api/admin/stats')
def admin_stats(uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 require_admin(uid)
 now=datetime.utcnow();today=now.replace(hour=0,minute=0,second=0,microsecond=0);yesterday=today-timedelta(days=1);week=now-timedelta(days=7);month=now-timedelta(days=30)
 def count_profiles(start=None,end=None):
  q=select(func.count(Profile.id)).where(Profile.is_virtual.is_(False))
  if start is not None:q=q.where(Profile.created_at>=start)
  if end is not None:q=q.where(Profile.created_at<end)
  return int(db.scalar(q) or 0)
 def active_count(start,end=None):
  q=select(func.count(UserActivity.c.telegram_id)).where(UserActivity.c.last_active_at>=start)
  if end is not None:q=q.where(UserActivity.c.last_active_at<end)
  return int(db.scalar(q) or 0)
 langs={str(k):int(v) for k,v in db.execute(select(LanguagePreference.language,func.count()).group_by(LanguagePreference.language)).all()}
 genders={str(k):int(v) for k,v in db.execute(select(Profile.gender,func.count()).where(Profile.is_virtual.is_(False)).group_by(Profile.gender)).all()}
 return {'total_users':count_profiles(),'new_users':{'today':count_profiles(today),'yesterday':count_profiles(yesterday,today),'week':count_profiles(week),'month':count_profiles(month)},'active_users':{'today':active_count(today),'yesterday':active_count(yesterday,today),'week':active_count(week),'month':active_count(month)},'languages':langs,'genders':genders,'reports_new':int(db.scalar(select(func.count(Report.id)).where(Report.status=='new')) or 0),'profiles_active':int(db.scalar(select(func.count(Profile.id)).where(Profile.active.is_(True),Profile.is_virtual.is_(False))) or 0),'matches_total':int(db.scalar(select(func.count(Match.id))) or 0),'messages_total':int(db.scalar(select(func.count(Message.id))) or 0)}

@app.get('/api/admin/users')
def admin_users(q:str='',limit:int=50,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 require_admin(uid);limit=max(1,min(limit,100));stmt=select(Profile).where(Profile.is_virtual.is_(False)).order_by(desc(Profile.created_at)).limit(limit)
 if q.strip():
  term='%'+q.strip()+'%'
  stmt=select(Profile).where(Profile.is_virtual.is_(False),or_(Profile.name.ilike(term),Profile.city.ilike(term),Profile.telegram_id.cast(String).ilike(term))).order_by(desc(Profile.created_at)).limit(limit)
 rows=db.scalars(stmt).all()
 return {'users':[{'id':p.id,'telegram_id':p.telegram_id,'name':p.name,'city':p.city,'gender':p.gender,'active':p.active,'blocked':p.is_blocked,'warnings':p.warning_count} for p in rows]}

@app.post('/api/admin/users/{profile_id}/toggle')
def admin_toggle_user(profile_id:int,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 require_admin(uid);p=db.get(Profile,profile_id)
 if not p or p.is_virtual:raise HTTPException(404,'Пользователь не найден')
 p.active=not p.active;db.commit();return {'active':p.active}

@app.post('/api/admin/reports/{report_id}/action')
async def admin_report_action(report_id:int,d:dict,request:Request,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 require_admin(uid);r=db.get(Report,report_id)
 if not r:raise HTTPException(404,'Жалоба не найдена')
 action=d.get('action');note=str(d.get('note') or '')[:500]
 if r.status!='new':raise HTTPException(409,'Жалоба уже обработана')
 p=db.get(Profile,r.target_id)
 if not p:raise HTTPException(404,'Анкета пользователя не найдена')
 if action=='block':
  p.is_blocked=True;p.active=False
 elif action=='warn':
  p.warning_count=(p.warning_count or 0)+1
 elif action=='clear':
  pass
 else:raise HTTPException(400,'Неизвестное действие')
 db.execute(text('INSERT INTO moderation_actions(profile_id,report_id,action,note) VALUES (:pid,:rid,:a,:n)'),{'pid':p.id,'rid':r.id,'a':action,'n':note})
 r.status={'block':'blocked','warn':'warned','clear':'cleared'}[action]
 db.commit()
 bot=getattr(request.app.state,'bot',None)
 if bot:
  try:
   if action=='warn': await bot.send_message(p.telegram_id,'⚠️ Администрация LOVEE вынесла вам предупреждение. Пожалуйста, соблюдайте правила сообщества. Повторные нарушения могут привести к блокировке.')
   elif action=='block': await bot.send_message(p.telegram_id,'Ваш аккаунт LOVEE заблокирован администрацией за нарушение правил. Если считаете это ошибкой, обратитесь в поддержку.')
  except Exception: log.exception('Could not notify moderated user')
 return {'ok':True,'action':action,'warnings':p.warning_count,'blocked':p.is_blocked}

@app.post('/api/admin/users/{profile_id}/unblock')
def admin_unblock_user(profile_id:int,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 require_admin(uid);p=db.get(Profile,profile_id)
 if not p:raise HTTPException(404,'Пользователь не найден')
 p.is_blocked=False;p.active=True;db.commit();return {'ok':True}
 
@app.get('/api/admin/reports')
def admin_reports(uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 require_admin(uid);rows=db.scalars(select(Report).order_by(Report.status,desc(Report.id)).limit(100)).all();out=[]
 for r in rows:
  reporter=db.get(Profile,r.reporter_id);target=db.get(Profile,r.target_id)
  out.append({'id':r.id,'reason':r.reason,'status':r.status,'reporter':reporter.name if reporter else 'Удалён','target':target.name if target else 'Удалён','target_id':r.target_id,'target_blocked':bool(target.is_blocked) if target else False,'target_warnings':int(target.warning_count or 0) if target else 0})
 return {'reports':out}

@app.post('/api/admin/reports/{report_id}/resolve')
def admin_resolve_report(report_id:int,uid:int=Depends(telegram_user),db:Session=Depends(get_db)):
 require_admin(uid);r=db.get(Report,report_id)
 if not r:raise HTTPException(404,'Жалоба не найдена')
 r.status='cleared';db.commit();return {'ok':True}
