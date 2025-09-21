# YatraSage AI Backend (FastAPI)

## Local
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
# -> http://127.0.0.1:8000/docs
