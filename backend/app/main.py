from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import stock, compare

app = FastAPI(
    title="股票看板 API",
    description="股票财务数据分析看板后端API",
    version="1.0.0"
)

# 配置CORS，允许前端访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://localhost:8501"],  # Streamlit默认端口8501
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(stock.router, prefix="/api", tags=["股票"])
app.include_router(compare.router, prefix="/api", tags=["对比"])


@app.get("/")
async def root():
    return {"message": "股票看板 API 服务运行中"}


@app.get("/health")
async def health():
    return {"status": "healthy"}

