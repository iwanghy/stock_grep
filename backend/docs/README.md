# 后端文档

## 文档目录

- [财务指标计算方法](./CALCULATION_METHODS.md) - 详细说明各项财务指标的计算逻辑和公式

## 快速导航

### 核心功能

1. **数据获取** (`app/services/data_fetcher.py`)
   - 股票基本信息获取
   - 价格数据获取（支持多 API 备用方案）
   - 财务数据获取（支持多 API 备用方案）

2. **指标计算** (`app/services/calculator.py`)
   - ROE（净资产收益率）计算
   - 盈利能力稳定性评分
   - 自由现金流（FCF）计算
   - 资产负债率计算
   - 流动比率计算

3. **API 接口** (`app/api/routes/`)
   - 单股票查询接口
   - 多股票对比接口
   - 股票搜索接口

### 技术架构

- **框架**：FastAPI
- **数据源**：akshare
- **缓存**：内存缓存（24小时财务数据，5分钟价格数据）
- **异步处理**：使用 ThreadPoolExecutor 处理同步的 akshare API 调用

### 数据流程

```
用户请求 → API 路由 → 数据获取服务 → akshare API
                ↓
            指标计算服务
                ↓
            返回结果
```

## 相关文档

- [前端文档](../../frontend/README.md)
- [项目 README](../../README.md)

