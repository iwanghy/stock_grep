# 股票看板

一个基于 FastAPI + React 的股票财务数据分析看板，支持单股票分析和多股票对比。

## 功能特性

### 核心功能
1. **持续稳定的盈利能力分析** - 展示多年营收和净利润趋势
2. **净资产收益率（ROE）** - 计算并展示ROE历史趋势
3. **自由现金流** - 计算并可视化自由现金流
4. **负债情况** - 展示资产负债率等负债指标
5. **股票当前价格** - 实时价格和技术指标（PE、PB、PS等）
6. **其他指标** - 净利润率、增长率等综合分析

### 页面功能
- **单股票分析页面** - 详细展示单个股票的财务指标和趋势图表
- **多股票对比页面** - 横向对比多个股票的关键指标

## 技术架构

### 后端
- FastAPI - 高性能Python Web框架
- akshare - A股数据获取
- pandas/numpy - 数据处理和计算
- 内存缓存 - 减少API调用

### 前端
- Streamlit - Python Web 应用框架
- Plotly - 数据可视化
- requests - HTTP 客户端

## 环境要求

### 后端
- **Python**: >= 3.10 (推荐 3.10 或 3.11)
- 使用 `python --version` 检查版本

### 前端
- **Python**: >= 3.10 (推荐 3.10 或 3.11)
- **Streamlit**: Web 应用框架
- 使用 `python --version` 检查版本
- 详细安装指南请参考 [frontend/README.md](frontend/README.md)

## 文档

- [后端文档](backend/docs/README.md) - 后端 API 和计算逻辑说明
- [财务指标计算方法](backend/docs/CALCULATION_METHODS.md) - ROE、稳定性评分等指标的计算方法详解
- [命令行报表工具](backend/README.md#命令行工具) - 直接生成 TXT 报表

## 快速开始

### 后端启动

**重要**: 必须在 `backend` 目录下运行

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

或者使用启动脚本（Windows）：
```bash
cd backend
start.bat
```

**测试后端功能**：
```bash
cd backend
python test_api.py
```

后端API文档: http://localhost:8000/docs

### 前端启动

```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

前端应用: http://localhost:8501

**注意**：确保后端 FastAPI 服务已启动（运行在 http://localhost:8000）

## 项目结构

```
stock/
├── backend/              # 后端服务
│   ├── app/
│   │   ├── api/         # API路由
│   │   ├── services/    # 业务逻辑
│   │   ├── models/      # 数据模型
│   │   └── utils/       # 工具函数
│   └── requirements.txt
├── frontend/            # 前端应用（Streamlit）
│   ├── app.py           # Streamlit 主应用
│   ├── pages/           # 页面模块
│   │   ├── stock_detail.py
│   │   └── stock_compare.py
│   ├── utils/           # 工具模块
│   │   └── api_client.py
│   └── requirements.txt
└── README.md
```

## API接口

- `GET /api/stock/{code}` - 获取单股票详细信息
- `GET /api/stock/{code}/financials` - 获取财务数据
- `GET /api/stock/{code}/price` - 获取价格数据
- `POST /api/stocks/compare` - 多股票对比
- `GET /api/stocks/search` - 搜索股票

## 使用说明

1. 在单股票分析页面输入股票代码（如：000001）查看详情
2. 在多股票对比页面添加多个股票代码进行对比
3. 查看财务趋势图表和关键指标

## 注意事项

- akshare 数据获取可能需要网络连接
- 部分数据可能需要时间加载，请耐心等待
- 数据缓存时间：财务数据24小时，价格数据5分钟

