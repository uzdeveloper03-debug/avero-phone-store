from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase,sessionmaker
from .config import settings
u=settings.database_url
if u.startswith('postgres://'): u=u.replace('postgres://','postgresql+psycopg://',1)
elif u.startswith('postgresql://'): u=u.replace('postgresql://','postgresql+psycopg://',1)
engine=create_engine(u,pool_pre_ping=True,connect_args={'check_same_thread':False} if u.startswith('sqlite') else {})
SessionLocal=sessionmaker(bind=engine,autoflush=False,autocommit=False)
class Base(DeclarativeBase): pass
def get_db():
 db=SessionLocal()
 try: yield db
 finally: db.close()
