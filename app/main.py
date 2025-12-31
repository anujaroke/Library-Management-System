from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api import auth, books, members, transactions, reports, categories
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Library Management System")

# CORS (Optional, but good for local dev if needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(books.router, prefix="/books", tags=["Books"])
app.include_router(members.router, prefix="/members", tags=["Members"])
app.include_router(transactions.router, prefix="/transactions", tags=["Transactions"])
app.include_router(reports.router, prefix="/reports", tags=["Reports"])
app.include_router(categories.router, prefix="/categories", tags=["Categories"])

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Mount Static Files
app.mount("/", StaticFiles(directory="static", html=True), name="static")
