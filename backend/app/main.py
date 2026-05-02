from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.database import engine, Base
from app.routers import auth, challenges, referrals

app = FastAPI(title="Fortune API", version="1.0.0", docs_url="/docs", redoc_url="/redoc")

# CORS - في الإنتاج حدد النطاقات بدل "*"
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app.include_router(auth.router)
app.include_router(challenges.router)
app.include_router(referrals.router)

@app.get("/health")
async def health():
    return {"status": "ok", "app": "Fortune API"}
