# 股票看板前端（Streamlit）

基于 Streamlit 的股票分析看板前端应用。

## 环境要求

- **Python**: >= 3.10 (推荐 3.10 或 3.11)
- **后端服务**: 需要先启动 FastAPI 后端服务（默认运行在 http://localhost:8000）

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行应用

```bash
streamlit run app.py
```

应用将在浏览器中自动打开，默认地址：http://localhost:8501

## 功能说明

### 单股票分析
- 输入股票代码查看详细信息
- 展示盈利能力趋势、ROE、自由现金流、负债情况等指标
- 提供财务指标明细表格

### 多股票对比
- 输入多个股票代码（用逗号分隔）
- 横向对比关键指标
- 提供可视化对比图表

## 配置

如果需要修改后端 API 地址，编辑 `utils/api_client.py` 中的 `API_BASE_URL` 变量。

## 注意事项

- 确保后端 FastAPI 服务已启动
- 首次加载数据可能需要一些时间，请耐心等待
- 如果遇到连接错误，请检查后端服务是否正常运行

