"""
数据验证工具模块

提供财务数据验证和异常检测功能
"""
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class FinancialDataValidator:
    """财务数据验证器"""

    # 必填字段
    REQUIRED_FIELDS = ['year', 'revenue', 'net_profit', 'total_assets',
                       'total_liabilities', 'shareholders_equity',
                       'operating_cash_flow', 'capital_expenditure']

    # 异常波动阈值（百分比）
    ANOMALY_GROWTH_THRESHOLD = 200.0  # 增长超过200%视为异常
    ANOMALY_DECLINE_THRESHOLD = -80.0  # 下降超过80%视为异常

    def validate_financial_record(self, record: Dict[str, Any]) -> List[str]:
        """
        验证单条财务记录

        Args:
            record: 财务数据记录字典

        Returns:
            警告消息列表，如果为空则表示验证通过
        """
        warnings = []

        # 检查必填字段
        missing_fields = [field for field in self.REQUIRED_FIELDS if field not in record]
        if missing_fields:
            warnings.append(f"缺少必填字段：{', '.join(missing_fields)}")

        # 检查年份格式
        year = record.get('year', '')
        if not year or not year.isdigit() or len(year) != 4:
            warnings.append(f"年份格式无效：{year}")

        # 检查数值合理性
        revenue = record.get('revenue', 0)
        net_profit = record.get('net_profit', 0)
        total_assets = record.get('total_assets', 0)
        total_liabilities = record.get('total_liabilities', 0)
        shareholders_equity = record.get('shareholders_equity', 0)
        operating_cash_flow = record.get('operating_cash_flow', 0)
        capital_expenditure = record.get('capital_expenditure', 0)

        # 检查总资产应大于0（除非是特殊行业）
        if total_assets <= 0:
            warnings.append(f"{year}年：总资产为0或负数，可能存在数据问题")

        # 检查数据一致性：总资产 = 总负债 + 股东权益（允许小的浮点误差）
        if total_assets > 0 and abs(total_assets - (total_liabilities + shareholders_equity)) > 0.01:
            diff = abs(total_assets - (total_liabilities + shareholders_equity))
            warnings.append(
                f"{year}年：数据不一致，总资产({total_assets:.2f}亿元) "
                f"≠ 总负债({total_liabilities:.2f}亿元) + 股东权益({shareholders_equity:.2f}亿元)，"
                f"差异：{diff:.2f}亿元"
            )

        # 检查资产负债率合理性（0-100%之间，金融企业可能超过100%）
        if total_assets > 0:
            debt_ratio = (total_liabilities / total_assets) * 100
            if debt_ratio < 0:
                warnings.append(f"{year}年：资产负债率为负数({debt_ratio:.2f}%)，数据异常")
            elif debt_ratio > 150:  # 超过150%需要特别关注
                warnings.append(f"{year}年：资产负债率异常高({debt_ratio:.2f}%)，请核实数据")

        # 检查营收和净利润的合理性（通常不应为负，除非特殊行业）
        # 这里只记录警告，不阻止，因为某些行业（如周期性行业）可能出现亏损
        if revenue < 0:
            warnings.append(f"{year}年：营业收入为负数({revenue:.2f}亿元)，请核实")

        # 检查股东权益不应为负（除非是资不抵债的情况）
        if shareholders_equity < 0:
            warnings.append(f"{year}年：股东权益为负数({shareholders_equity:.2f}亿元)，可能存在资不抵债")

        return warnings

    def detect_anomalies(self, financial_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        检测数据异常

        Args:
            financial_list: 财务数据列表（按年份排序）

        Returns:
            包含异常检测结果的字典：
            {
                "warnings": [...],  # 警告列表
                "anomalies": [...],  # 异常列表
                "validation_score": 0.95,  # 数据质量评分（0-1）
                "missing_years": [...],  # 缺失的年份
            }
        """
        if not financial_list:
            return {
                "warnings": ["财务数据列表为空"],
                "anomalies": [],
                "validation_score": 0.0,
                "missing_years": []
            }

        # 按年份排序
        sorted_data = sorted(financial_list, key=lambda x: x.get('year', ''))

        warnings = []
        anomalies = []

        # 验证每条记录
        for record in sorted_data:
            record_warnings = self.validate_financial_record(record)
            warnings.extend(record_warnings)

        # 检测异常波动
        if len(sorted_data) >= 2:
            for i in range(1, len(sorted_data)):
                prev = sorted_data[i-1]
                curr = sorted_data[i]

                prev_revenue = prev.get('revenue', 0)
                curr_revenue = curr.get('revenue', 0)
                prev_profit = prev.get('net_profit', 0)
                curr_profit = curr.get('net_profit', 0)

                # 检测营收异常波动
                if prev_revenue != 0:
                    revenue_growth = ((curr_revenue - prev_revenue) / abs(prev_revenue)) * 100
                    if revenue_growth > self.ANOMALY_GROWTH_THRESHOLD:
                        anomalies.append({
                            "type": "revenue_surge",
                            "year": curr.get('year'),
                            "message": f"营收异常增长：{prev.get('year')}年({prev_revenue:.2f}亿元) "
                                     f"→ {curr.get('year')}年({curr_revenue:.2f}亿元)，"
                                     f"增长率{revenue_growth:.1f}%",
                            "severity": "warning"
                        })
                    elif revenue_growth < self.ANOMALY_DECLINE_THRESHOLD:
                        anomalies.append({
                            "type": "revenue_decline",
                            "year": curr.get('year'),
                            "message": f"营收异常下降：{prev.get('year')}年({prev_revenue:.2f}亿元) "
                                     f"→ {curr.get('year')}年({curr_revenue:.2f}亿元)，"
                                     f"下降率{abs(revenue_growth):.1f}%",
                            "severity": "warning"
                        })

                # 检测净利润异常波动
                if prev_profit != 0:
                    profit_growth = ((curr_profit - prev_profit) / abs(prev_profit)) * 100
                    if profit_growth > self.ANOMALY_GROWTH_THRESHOLD:
                        anomalies.append({
                            "type": "profit_surge",
                            "year": curr.get('year'),
                            "message": f"净利润异常增长：{prev.get('year')}年({prev_profit:.2f}亿元) "
                                     f"→ {curr.get('year')}年({curr_profit:.2f}亿元)，"
                                     f"增长率{profit_growth:.1f}%",
                            "severity": "warning"
                        })
                    elif profit_growth < self.ANOMALY_DECLINE_THRESHOLD:
                        anomalies.append({
                            "type": "profit_decline",
                            "year": curr.get('year'),
                            "message": f"净利润异常下降：{prev.get('year')}年({prev_profit:.2f}亿元) "
                                     f"→ {curr.get('year')}年({curr_profit:.2f}亿元)，"
                                     f"下降率{abs(profit_growth):.1f}%",
                            "severity": "warning"
                        })

        # 检测缺失年份（检查年份是否连续）
        missing_years = []
        if len(sorted_data) >= 2:
            years = [int(r.get('year', 0)) for r in sorted_data if r.get('year', '').isdigit()]
            if years:
                min_year = min(years)
                max_year = max(years)
                expected_years = set(range(min_year, max_year + 1))
                actual_years = set(years)
                missing_years = sorted(expected_years - actual_years)
                if missing_years:
                    warnings.append(f"缺失年份数据：{', '.join(map(str, missing_years))}")

        # 计算数据质量评分
        # 基础分100分，每有一个警告扣5分，每有一个异常扣10分
        score = 100.0
        score -= len(warnings) * 5
        score -= len(anomalies) * 10
        validation_score = max(0.0, min(1.0, score / 100.0))

        return {
            "warnings": warnings,
            "anomalies": anomalies,
            "validation_score": round(validation_score, 2),
            "missing_years": missing_years
        }

    def validate_and_detect(self, financial_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        验证并检测异常（便捷方法）

        Args:
            financial_list: 财务数据列表

        Returns:
            验证和异常检测结果
        """
        return self.detect_anomalies(financial_list)

