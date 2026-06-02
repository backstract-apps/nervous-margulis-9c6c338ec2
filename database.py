

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-cd50452e1e3340d88ddf5cc3a53fb5e1-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAzOTgxMTksInAiOnsicm9hIjp7Im5zIjpbIjAxOWU4N2ZmLTUxMDEtN2JkZi05NzNmLWI3OWQ2ZDg1ZTNlZiJdfSwicnciOnsibnMiOlsiMDE5ZTg3ZmYtNTEwMS03YmRmLTk3M2YtYjc5ZDZkODVlM2VmIl19fSwicmlkIjoiMGNmN2ZjODYtYTNlZC00Mjk2LThlZGMtYzQ0ZmIwMGEzOWY1In0.x3b6PrythovTNX0VUxx303dwVlEqPgKq1iayasS13Ke1oAsu6qbDMluM6Dbn_0BWmn-Wgth1sPtTjhWhykfcCA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

