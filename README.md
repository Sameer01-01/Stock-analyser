# AI-Powered Indian Stock Market Intelligence Platform

A production-ready, end-to-end stock analysis and intelligence platform analyzing NSE-listed stocks using real-time market data, technical indicators, fundamental metrics, institutional holdings, and financial news sentiment. The system integrates machine learning (XGBoost, LSTM) and NLP (FinBERT) to output explainable Buy/Sell/Hold recommendations.

---

## 🏗️ SYSTEM ARCHITECTURE

```
                                  +-------------------+
                                  |   Next.js 14 UI   |
                                  |  (Localhost:3000) |
                                  +---------+---------+
                                            |
                                            | REST API (HTTP)
                                            v
                                  +---------+---------+
                                  |  FastAPI Backend  | <----+
                                  |  (Localhost:8000) |      |
                                  +----+----+----+----+      |
                                       |    |    |           | Triggers
                                       |    |    |           | updates
         +-----------------------------+    |    +-------+   |
         |                                  |            |   |
         v                                  v            v   |
+--------+--------+                +--------+--------+  +----+----+----+
|   PostgreSQL    |                |      Redis      |  |   Apache     |
| (Localhost:5432)|                | (Localhost:6379)|  |   Airflow    |
|   [DB Storage]  |                | [Result Cache]  |  |   Scheduler  |
+--------+--------+                +-----------------+  +--------------+
         |
         |
         v
+--------+--------+
|   MLflow UI     |
| (Localhost:5000)|
| [Model Registry]|
+-----------------+
```

---

## 🛠️ TECH STACK

- **Backend**: FastAPI, SQLAlchemy ORM, Alembic, Pydantic, python-jose, passlib, Uvicorn, Celery.
- **Frontend**: Next.js 14 (App Router), TypeScript, Tailwind CSS, Recharts, TanStack React Query, Zustand.
- **Machine Learning**: XGBoost, TensorFlow (LSTM), Transformers (FinBERT), SHAP, ta (Technical Analysis).
- **MLOps & Infrastructure**: Docker & Docker Compose, PostgreSQL 15, Redis 7, Apache Airflow 2.9, MLflow 2.12, DVC 3.x.

---

## ⚡ QUICK START

The easiest way to orchestrate all services is using **Docker Compose**:

### Prerequisites
- Docker (v20.10+)
- Docker Compose (v2.0+)

### Spin up the environment
From the root directory, run:
```bash
docker-compose up --build -d
```

Once running, the services will be available at:
- **Next.js Frontend**: `http://localhost:3000`
- **FastAPI Documentation**: `http://localhost:8000/docs`
- **Apache Airflow DAG Manager**: `http://localhost:8080` (credentials: `airflow`/`airflow`)
- **MLflow Tracking Server**: `http://localhost:5000`

---

## 🔧 MANUAL DEVELOPMENT SETUP

If you want to run services locally without containers:

### 1. Backend Service
1. Install Python 3.11.
2. Navigate to `backend/`:
   ```bash
   cd backend
   ```
3. Initialize virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Apply Alembic migrations:
   ```bash
   alembic upgrade head
   ```
6. Start dev server:
   ```bash
   uvicorn app.main:app --reload
   ```

### 2. Frontend Service
1. Navigate to `frontend/`:
   ```bash
   cd frontend
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Start dev server:
   ```bash
   npm run dev
   ```

---

## 🤖 MACHINE LEARNING ENGINE

1. **FinBERT News NLP**: Classifies Indian financial news headlines into sentiment classes, producing weighted daily sentiment trends.
2. **XGBoost Classifier**: Multi-class model outputting class probabilities (BUY/HOLD/SELL) based on technical, fundamental, and ownership features.
3. **LSTM Time-Series Network**: Neural sequence predictor trained on a 60-day window to forecast next-day price momentum.
4. **SHAP (Shapley Additive exPlanations)**: Breaks down XGBoost class outputs to explain exactly which factors contributed positively or negatively to the final rating.
5. **Ensemble Aggregator**: Integrates models with custom weight thresholds:
   - XGBoost: 40%
   - LSTM: 30%
   - news sentiment: 15%
   - fundamental health: 10%
   - institutional QoQ shifts: 5%

---

## 📜 LICENSE

For educational research only. Past performance is not indicative of future returns. Not financial advice.
