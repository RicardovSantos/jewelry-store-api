from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import products, categories, auth, addresses, coupons, orders, payments, newsletter, admin

app = FastAPI(title="Demo Semijoias API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Order-Token"],
)

app.include_router(products.router)
app.include_router(categories.router)
app.include_router(auth.router)
app.include_router(addresses.router)
app.include_router(coupons.router)
app.include_router(orders.router)
app.include_router(payments.router)
app.include_router(newsletter.router)
app.include_router(admin.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
