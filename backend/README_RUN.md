# Backend Clean Build (2025-09-13T05:15:09.398042Z)

## 1) Setup venv & deps
```powershell
cd "/mnt/data/_backend_build/backend"
.\.venv\Scriptsctivate
python -m pip install -U pip
python -m pip install fastapi uvicorn sqlalchemy alembic pydantic pydantic-settings python-multipart
# Postgres: python -m pip install "psycopg[binary]"
# MySQL:    python -m pip install PyMySQL
```

## 2) DB URL
```powershell
$env:DATABASE_URL = "sqlite:///./dev.db"
# Hoặc: postgresql+psycopg://user:pass@localhost:5432/dbname
# Hoặc: mysql+pymysql://user:pass@localhost:3306/dbname
```

## 3) Alembic
```powershell
python -m alembic revision --autogenerate -m "init"
python -m alembic upgrade head
```

## 4) Run server
```powershell
uvicorn app.main:app --reload
```
