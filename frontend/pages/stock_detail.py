import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from utils.api_client import APIClient


def show():
    """单股票分析页面"""
    st.title("📊 单股票分析")
    st.markdown("---")

    # 股票代码输入
    col1, col2 = st.columns([3, 1])
    with col1:
        stock_code = st.text_input(
            "输入股票代码",
            value="000001",
            placeholder="例如：000001",
            help="输入6位A股股票代码"
        )
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        search_btn = st.button("🔍 查询", type="primary", use_container_width=True)

    if search_btn or stock_code:
        if not stock_code or len(stock_code) != 6:
            st.warning("请输入6位股票代码")
            return

        with st.spinner("正在获取股票数据..."):
            stock_info = APIClient.get_stock_info(stock_code)

        if not stock_info:
            st.error("获取股票数据失败，请检查股票代码是否正确，或确认后端服务是否运行")
            return

        # 显示基本信息
        basic_info = stock_info.get("basic_info", {})
        price_data = stock_info.get("price", {})
        financials = stock_info.get("financials", {})

        # 股票基本信息卡片
        st.markdown("### 📋 股票基本信息")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("股票代码", basic_info.get("code", "-"))
        with col2:
            st.metric("股票名称", basic_info.get("name", "-"))
        with col3:
            current_price = price_data.get("current_price", 0)
            change = price_data.get("change", 0)
            st.metric(
                "当前价格",
                f"¥{current_price:.2f}",
                delta=f"{change:+.2f}" if change else None
            )
        with col4:
            change_percent = price_data.get("change_percent", 0)
            st.metric(
                "涨跌幅",
                f"{change_percent:.2f}%",
                delta=f"{change_percent:+.2f}%" if change_percent else None
            )

        # 技术指标
        if price_data.get("pe") or price_data.get("pb") or price_data.get("ps"):
            st.markdown("### 📈 技术指标")
            tech_cols = st.columns(4)
            if price_data.get("pe"):
                tech_cols[0].metric("PE (市盈率)", f"{price_data['pe']:.2f}")
            if price_data.get("pb"):
                tech_cols[1].metric("PB (市净率)", f"{price_data['pb']:.2f}")
            if price_data.get("ps"):
                tech_cols[2].metric("PS (市销率)", f"{price_data['ps']:.2f}")
            if price_data.get("market_cap"):
                # 注意：market_cap 可能仍然是元单位，需要转换
                # 如果后端统一为亿元，则不需要转换
                market_cap = price_data['market_cap'] / 100000000  # 转换为亿元
                tech_cols[3].metric("总市值", f"{market_cap:.2f}亿元")

        st.markdown("---")

        # 财务数据
        financial_data = financials.get("data", [])
        if not financial_data:
            st.warning("暂无财务数据")
            return

        # 显示数据质量警告
        warnings = financials.get("warnings", [])
        anomalies = financials.get("anomalies", [])
        validation_score = financials.get("validation_score", 1.0)

        if warnings or anomalies:
            st.markdown("### ⚠️ 数据质量提示")
            if validation_score < 0.8:
                st.error(f"数据质量评分：{validation_score:.2%}（较低）")
            elif validation_score < 0.95:
                st.warning(f"数据质量评分：{validation_score:.2%}（一般）")
            else:
                st.info(f"数据质量评分：{validation_score:.2%}（良好）")

            if warnings:
                with st.expander("查看数据验证警告", expanded=False):
                    for warning in warnings:
                        st.warning(warning)

            if anomalies:
                with st.expander("查看数据异常", expanded=False):
                    for anomaly in anomalies:
                        st.warning(f"{anomaly.get('message', '')} (类型: {anomaly.get('type', 'unknown')})")

        # 转换为 DataFrame
        df = pd.DataFrame(financial_data)
        df = df.sort_values("year")  # 按年份排序

        # 计算指标
        indicators = financials.get("indicators", {})
        indicator_list = indicators.get("indicators", [])

        if indicator_list:
            indicator_df = pd.DataFrame(indicator_list)
            indicator_df = indicator_df.sort_values("year")
        else:
            # 如果没有计算好的指标，手动计算
            indicator_df = calculate_indicators(df)

        # 盈利能力趋势图
        st.markdown("### 💰 盈利能力趋势")
        fig_profit = go.Figure()
        fig_profit.add_trace(go.Scatter(
            x=df["year"],
            y=df["revenue"],  # 已经是亿元单位
            name="营业收入",
            mode="lines+markers",
            line=dict(color="#1890ff", width=2)
        ))
        fig_profit.add_trace(go.Scatter(
            x=df["year"],
            y=df["net_profit"],  # 已经是亿元单位
            name="净利润",
            mode="lines+markers",
            line=dict(color="#52c41a", width=2)
        ))
        fig_profit.update_layout(
            title="营业收入与净利润趋势",
            xaxis_title="年份",
            yaxis_title="金额（亿元）",
            hovermode="x unified",
            height=400
        )
        st.plotly_chart(fig_profit, use_container_width=True)

        # ROE 趋势图
        st.markdown("### 📊 ROE (净资产收益率) 趋势")
        if "roe" in indicator_df.columns:
            fig_roe = go.Figure()
            fig_roe.add_trace(go.Bar(
                x=indicator_df["year"],
                y=indicator_df["roe"],
                name="ROE",
                marker_color="#1890ff"
            ))
            fig_roe.update_layout(
                title="ROE 历史趋势",
                xaxis_title="年份",
                yaxis_title="ROE (%)",
                height=400
            )
            st.plotly_chart(fig_roe, use_container_width=True)

        # 自由现金流图
        st.markdown("### 💵 自由现金流趋势")
        if "fcf" in indicator_df.columns:
            fig_fcf = go.Figure()
            colors = ["#52c41a" if x >= 0 else "#ff4d4f" for x in indicator_df["fcf"]]
            fig_fcf.add_trace(go.Bar(
                x=indicator_df["year"],
                y=indicator_df["fcf"],  # 已经是亿元单位
                name="自由现金流",
                marker_color=colors
            ))
            fig_fcf.update_layout(
                title="自由现金流历史趋势",
                xaxis_title="年份",
                yaxis_title="金额（亿元）",
                height=400
            )
            st.plotly_chart(fig_fcf, use_container_width=True)

        # 负债情况图
        st.markdown("### 📉 负债情况")
        if "debt_ratio" in indicator_df.columns:
            fig_debt = go.Figure()
            fig_debt.add_trace(go.Scatter(
                x=indicator_df["year"],
                y=indicator_df["debt_ratio"],
                name="资产负债率",
                mode="lines+markers",
                fill="tonexty",
                line=dict(color="#faad14", width=2)
            ))
            fig_debt.update_layout(
                title="资产负债率趋势",
                xaxis_title="年份",
                yaxis_title="资产负债率 (%)",
                yaxis_range=[0, 100],
                height=400
            )
            st.plotly_chart(fig_debt, use_container_width=True)

        # 盈利能力稳定性分析
        profitability_stability = indicators.get("profitability_stability", {})
        if profitability_stability:
            st.markdown("### 📈 盈利能力稳定性分析")
            col1, col2, col3 = st.columns(3)
            col1.metric(
                "平均增长率",
                f"{profitability_stability.get('avg_growth_rate', 0):.2f}%"
            )
            col2.metric(
                "稳定性评分",
                f"{profitability_stability.get('stability_score', 0):.2f}"
            )
            is_stable = profitability_stability.get("is_stable", False)
            col3.metric(
                "稳定性",
                "✅ 稳定" if is_stable else "⚠️ 不稳定"
            )

        # 财务指标详细表格
        st.markdown("### 📋 财务指标明细")
        display_df = indicator_df.copy()
        # 重命名列以显示单位（数据已经是亿元单位）
        if "revenue" in display_df.columns:
            display_df["营业收入(亿元)"] = display_df["revenue"]
        if "net_profit" in display_df.columns:
            display_df["净利润(亿元)"] = display_df["net_profit"]
        if "fcf" in display_df.columns:
            display_df["自由现金流(亿元)"] = display_df["fcf"]

        # 选择要显示的列
        columns_to_show = ["year"]
        for col in ["营业收入(亿元)", "净利润(亿元)", "roe", "自由现金流(亿元)", "debt_ratio"]:
            if col in display_df.columns:
                columns_to_show.append(col)

        st.dataframe(
            display_df[columns_to_show].style.format({
                "营业收入(亿元)": "{:.2f}",
                "净利润(亿元)": "{:.2f}",
                "roe": "{:.2f}",
                "自由现金流(亿元)": "{:.2f}",
                "debt_ratio": "{:.2f}"
            }),
            use_container_width=True
        )


def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """计算财务指标"""
    indicators = []
    df_sorted = df.sort_values("year").reset_index(drop=True)

    for i in range(len(df_sorted)):
        row = df_sorted.iloc[i]
        year = row.get("year", "")
        revenue = row.get("revenue", 0)
        net_profit = row.get("net_profit", 0)
        shareholders_equity = row.get("shareholders_equity", 0)
        operating_cash_flow = row.get("operating_cash_flow", 0)
        capital_expenditure = row.get("capital_expenditure", 0)
        total_liabilities = row.get("total_liabilities", 0)
        total_assets = row.get("total_assets", 0)

        # 计算 ROE
        prev_equity = df_sorted.iloc[i-1]["shareholders_equity"] if i > 0 else shareholders_equity
        avg_equity = (shareholders_equity + prev_equity) / 2
        roe = (net_profit / avg_equity * 100) if avg_equity > 0 else 0

        # 计算自由现金流
        fcf = operating_cash_flow - capital_expenditure

        # 计算资产负债率
        debt_ratio = (total_liabilities / total_assets * 100) if total_assets > 0 else 0

        indicators.append({
            "year": year,
            "revenue": revenue,
            "net_profit": net_profit,
            "roe": roe,
            "fcf": fcf,
            "debt_ratio": debt_ratio
        })

    return pd.DataFrame(indicators)

