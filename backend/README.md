# 股票看板后端 API

基于 FastAPI 的股票财务数据分析后端服务。

## 功能特性

- 获取股票基本信息
- 获取财务数据（盈利能力、ROE、现金流、负债等）
- 获取实时价格数据
- 多股票对比分析
- 数据缓存机制

## 环境要求

- **Python 版本**: >= 3.10 (推荐 3.10 或 3.11)
  - Python 3.9 最低支持，但建议使用 3.10+ 以获得更好的性能和兼容性
  - 可以使用 `python --version` 检查当前版本
- **Tushare Token（可选）**：
  - 历史行情的兜底数据源使用 Tushare，如需启用请在环境变量中设置 `TUSHARE_TOKEN`
  - 没有配置该 token 时会自动跳过 Tushare，可使用其他数据源

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行服务

**重要**: 需要在 `backend` 目录下运行以下命令

```bash
# Windows
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 或使用启动脚本（Windows）
start.bat

# Linux/Mac
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 文档

详细的技术文档请参考 [docs/](./docs/) 目录：

- [财务指标计算方法](./docs/CALCULATION_METHODS.md) - ROE、稳定性评分、FCF 等指标的计算方法详解

## 命令行工具

可通过命令行生成股票财务报表（TXT）：

```bash
# 指定代码列表
python scripts/generate_report.py --codes 000001 002352 --output report.txt --chunk-size 5

# 或者从文件读取（支持 top-50.txt 这种格式）
python scripts/generate_report.py --codes-file ../top-50.txt --output top50-report.txt --chunk-size 5
```

参数说明：
- `--codes`：一个或多个股票代码
- `--codes-file`：包含股票代码的文本文件（自动解析形如 `名称: 600000.SH` 的行）
- `--output`：输出文件（默认 `stock_report.txt`）
- `--chunk-size`：每批处理的股票数量，默认 5（批次完成后会输出进度）

生成的报表会包含：
- 每只股票的基本信息、核心财务指标、盈利稳定性
- 基于最近 3.5 年月均价的线性回归趋势分析（给出趋势分位、偏离值，并提供 ASCII 可视化小图）

## 测试功能

### 单元测试（推荐）

运行单元测试验证所有功能模块：

```bash
cd backend
python run_tests.py
```

单元测试覆盖：
- Calculator 模块：所有指标计算功能
- DataFetcher 模块：数据获取和处理功能
- Cache 模块：缓存机制

详细测试说明请参考 [tests/README.md](tests/README.md)

服务启动后，访问：
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

## API 接口

- `GET /api/stock/{code}` - 获取单股票详细信息
- `GET /api/stock/{code}/financials` - 获取财务数据
- `GET /api/stock/{code}/price` - 获取价格数据
- `POST /api/stocks/compare` - 多股票对比
- `GET /api/stocks/search` - 搜索股票

## 数据源

- akshare: 主要数据源，获取A股财务和行情数据
- 爬虫: 补充数据源（可选）

