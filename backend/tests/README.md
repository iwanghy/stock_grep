# 单元测试说明

## 测试覆盖

### 1. Calculator 模块测试 (`test_calculator.py`)
测试所有指标计算功能：
- ✅ ROE（净资产收益率）计算
- ✅ 自由现金流（FCF）计算
- ✅ 资产负债率计算
- ✅ 流动比率计算
- ✅ 盈利能力稳定性分析
- ✅ 综合指标计算

### 2. DataFetcher 模块测试 (`test_data_fetcher.py`)
测试数据获取功能：
- ✅ 股票代码标准化
- ✅ 获取股票基本信息（成功/失败/异常情况）
- ✅ 获取价格数据（实时数据/历史数据/网络错误）
- ✅ 财务数据处理
- ✅ 股票搜索功能

### 3. Cache 模块测试 (`test_cache.py`)
测试缓存功能：
- ✅ 设置和获取缓存
- ✅ 缓存过期机制
- ✅ 删除和清空缓存
- ✅ 复杂数据类型支持

## 运行测试

### 运行所有测试
```bash
cd backend
python run_tests.py
```

### 运行特定测试模块
```bash
# 测试计算功能
python -m unittest tests.test_calculator

# 测试数据获取功能
python -m unittest tests.test_data_fetcher

# 测试缓存功能
python -m unittest tests.test_cache
```

### 运行单个测试用例
```bash
python -m unittest tests.test_calculator.TestCalculator.test_calculate_roe
```

## 测试原则

1. **最小可测试单元**：每个测试只测试一个功能点
2. **独立性**：测试之间相互独立，不依赖执行顺序
3. **Mock 外部依赖**：使用 mock 隔离 akshare API 等外部依赖
4. **覆盖边界情况**：测试正常情况、异常情况、边界条件

## 测试统计

- 总测试数：25
- 通过率：100%
- 测试模块：3个
- 测试用例覆盖：核心功能全覆盖

