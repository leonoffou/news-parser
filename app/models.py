import os
from playhouse.postgres_ext import PostgresqlExtDatabase, JSONField
from peewee import Model, TextField, BigIntegerField, IntegerField, DateTimeField, AutoField, UniqueConstraint

DB_NAME = os.getenv('DB_NAME', 'telegram_db')
DB_USER = os.getenv('DB_USER', 'tg_user')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'change_me')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', 5432))

database = PostgresqlExtDatabase(DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)


class BaseModel(Model):
    class Meta:
        database = database


class TelegramChannel(BaseModel):
    channel_username = TextField(primary_key=True)
    channel_id = BigIntegerField(null=True)
    channel_name = TextField(null=True)
    participants_count = IntegerField(null=True)
    channel_created = DateTimeField(null=True)
    channel_description = TextField(null=True)


class News(BaseModel):
    id = AutoField()
    channel_id = BigIntegerField(null=True)
    channel_username = TextField(null=True)
    message_id = BigIntegerField(null=False)
    time = DateTimeField(null=True)
    message = TextField(null=True)
    views = IntegerField(null=True)
    reposts = IntegerField(null=True)
    reactions = JSONField(null=True)
    media_links = JSONField(null=True)
    created_at = DateTimeField(null=False)

    class Meta:
        table_function = 'news'
        constraints = [UniqueConstraint('channel_id', 'message_id')]
