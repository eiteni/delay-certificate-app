from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func

# SQLAlchemyのモデルを定義するためのベースクラス
Base = declarative_base()

# usersテーブルを定義するクラス
class User(Base):
    __tablename__ = 'users'  # テーブル名を指定

    id = Column(Integer, primary_key=True, index=True)
    line_user_id = Column(String, unique=True, index=True, nullable=False) # LINEのユーザーID
    created_at = Column(DateTime(timezone=True), server_default=func.now()) # 作成日時