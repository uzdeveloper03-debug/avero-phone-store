from datetime import datetime
from sqlalchemy import String,Integer,BigInteger,Date,DateTime,Text,Boolean,ForeignKey,UniqueConstraint,LargeBinary
from sqlalchemy.orm import Mapped,mapped_column
from .db import Base
class Profile(Base):
 __tablename__='profiles'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 telegram_id:Mapped[int]=mapped_column(BigInteger,unique=True,index=True)
 name:Mapped[str]=mapped_column(String(40)); birth_date:Mapped[object]=mapped_column(Date)
 gender:Mapped[str]=mapped_column(String(16)); looking_for:Mapped[str]=mapped_column(String(16)); city:Mapped[str]=mapped_column(String(60))
 bio:Mapped[str]=mapped_column(String(500),default=''); interests:Mapped[str]=mapped_column(String(500),default=''); photos:Mapped[str]=mapped_column(Text,default='')
 active:Mapped[bool]=mapped_column(Boolean,default=True); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
 is_blocked:Mapped[bool]=mapped_column(Boolean,default=False); warning_count:Mapped[int]=mapped_column(Integer,default=0)
 is_virtual:Mapped[bool]=mapped_column(Boolean,default=False)
 persona_style:Mapped[str]=mapped_column(String(24),default='')
 virtual_photo_url:Mapped[str]=mapped_column(String(300),default='')
class Like(Base):
 __tablename__='likes'
 id:Mapped[int]=mapped_column(Integer,primary_key=True); from_id:Mapped[int]=mapped_column(ForeignKey('profiles.id'),index=True); to_id:Mapped[int]=mapped_column(ForeignKey('profiles.id'),index=True)
 __table_args__=(UniqueConstraint('from_id','to_id'),)
class Match(Base):
 __tablename__='matches'
 id:Mapped[int]=mapped_column(Integer,primary_key=True); user1_id:Mapped[int]=mapped_column(ForeignKey('profiles.id'),index=True); user2_id:Mapped[int]=mapped_column(ForeignKey('profiles.id'),index=True); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
 __table_args__=(UniqueConstraint('user1_id','user2_id'),)
class Message(Base):
 __tablename__='messages'
 id:Mapped[int]=mapped_column(Integer,primary_key=True); match_id:Mapped[int]=mapped_column(ForeignKey('matches.id'),index=True); sender_id:Mapped[int]=mapped_column(ForeignKey('profiles.id')); body:Mapped[str]=mapped_column(String(2000)); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
class Report(Base):
 __tablename__='reports'
 id:Mapped[int]=mapped_column(Integer,primary_key=True); reporter_id:Mapped[int]=mapped_column(ForeignKey('profiles.id')); target_id:Mapped[int]=mapped_column(ForeignKey('profiles.id')); reason:Mapped[str]=mapped_column(String(500)); status:Mapped[str]=mapped_column(String(20),default='new')
class Block(Base):
 __tablename__='blocks'
 id:Mapped[int]=mapped_column(Integer,primary_key=True); blocker_id:Mapped[int]=mapped_column(ForeignKey('profiles.id')); blocked_id:Mapped[int]=mapped_column(ForeignKey('profiles.id'))
 __table_args__=(UniqueConstraint('blocker_id','blocked_id'),)

class Pass(Base):
 __tablename__='passes'
 id:Mapped[int]=mapped_column(Integer,primary_key=True); from_id:Mapped[int]=mapped_column(ForeignKey('profiles.id'),index=True); to_id:Mapped[int]=mapped_column(ForeignKey('profiles.id'),index=True)
 __table_args__=(UniqueConstraint('from_id','to_id'),)

class LanguagePreference(Base):
 __tablename__='language_preferences'
 telegram_id:Mapped[int]=mapped_column(BigInteger,primary_key=True)
 language:Mapped[str]=mapped_column(String(2),default='ru')

class Photo(Base):
 __tablename__='profile_photos'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 profile_id:Mapped[int]=mapped_column(ForeignKey('profiles.id',ondelete='CASCADE'),index=True)
 mime_type:Mapped[str]=mapped_column(String(40))
 data:Mapped[bytes]=mapped_column(LargeBinary)
 created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
 is_primary:Mapped[bool]=mapped_column(Boolean,default=False)

class PendingPhoto(Base):
 __tablename__='pending_profile_photos'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 telegram_id:Mapped[int]=mapped_column(BigInteger,index=True)
 mime_type:Mapped[str]=mapped_column(String(40))
 data:Mapped[bytes]=mapped_column(LargeBinary)
 created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
class CallSignal(Base):
 __tablename__='call_signals'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 match_id:Mapped[int]=mapped_column(ForeignKey('matches.id',ondelete='CASCADE'),index=True)
 sender_id:Mapped[int]=mapped_column(ForeignKey('profiles.id'))
 recipient_id:Mapped[int]=mapped_column(ForeignKey('profiles.id'),index=True)
 kind:Mapped[str]=mapped_column(String(16))
 payload:Mapped[str]=mapped_column(Text,default='')
 created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
