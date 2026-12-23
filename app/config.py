from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    bot_token:str=''
    database_url:str='sqlite:///./tanishuv.db'
    webapp_url:str='http://localhost:8000'
    admin_telegram_ids:str=''
    secret_key:str='change-me'
    webhook_secret:str=''
    welcome_upload_key:str=''
    model_config=SettingsConfigDict(env_file='.env',extra='ignore',case_sensitive=False)
settings=Settings()
