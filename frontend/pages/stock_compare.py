import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.api_client import APIClient


def show():
    """多股票对比页面"""
    st.title("🔍 多股票对比")
    st.markdown("---")

    # 股票代码输入
    st.markdown("### 输入股票代码")
    stock_input = st.text_input(
        "输入股票代码（用逗号分隔）",
        value="000001,000002",
        placeholder="例如：000001,000002,600000",
        help="输入多个股票代码，用逗号分隔，最多10个"
    )

    col1, col2 = st.columns([1, 4])
    with col1:
        compare_btn = st.button("🔍 开始对比", type="primary", use_container_width=True)

    if compare_btn and stock_input:
        # 解析股票代码
        codes = [code.strip() for code in stock_input.split(",") if code.strip()]

        if len(codes) < 2:
            st.warning("至少需要2个股票代码进行对比")
            return

        if len(codes) > 10:
            st.warning("最多支持10个股票同时对比")
            codes = codes[:10]

        with st.spinner(f"正在获取 {len(codes)} 个股票的数据..."):
            compare_result = APIClient.compare_stocks(codes)

        if not compare_result:
            st.error("对比失败，请检查股票代码是否正确，或确认后端服务是否运行")
            return

        stock_data_list = compare_result.get("data", [])
        if not stock_data_list:
            st.warning("未获取到股票数据")
            return

        # 准备对比数据
        comparison_data = []
        for stock_data in stock_data_list:
            basic_info = stock_data.get("basic_info", {})
            price_data = stock_data.get("price", {})
            financials = stock_data.get("financials", {})
            financial_data = financials.get("data", [])

            # 计算指标
            if financial_data:
                latest = financial_data[0] if financial_data else {}
                prev = financial_data[1] if len(financial_data) > 1 else latest

                # 计算 ROE
                equity = latest.get("shareholders_equity", 0)
                prev_equity = prev.get("shareholders_equity", 0)
                avg_equity = (equity + prev_equity) / 2
                roe = (latest.get("net_profit", 0) / avg_equity * 100) if avg_equity > 0 else 0

                # 计算自由现金流
                fcf = latest.get("operating_cash_flow", 0) - latest.get("capital_expenditure", 0)

                # 计算资产负债率
                total_assets = latest.get("total_assets", 0)
                debt_ratio = (latest.get("total_liabilities", 0) / total_assets * 100) if total_assets > 0 else 0

                # 计算平均增长率
                net_profits = [d.get("net_profit", 0) for d in financial_data]
                growth_rates = []
                for i in range(1, len(net_profits)):
                    if net_profits[i-1] != 0:
                        rate = ((net_profits[i] - net_profits[i-1]) / abs(net_profits[i-1])) * 100
                        growth_rates.append(rate)
                avg_growth = sum(growth_rates) / len(growth_rates) if growth_rates else 0
            else:
                roe = 0
                fcf = 0
                debt_ratio = 0
                avg_growth = 0

            comparison_data.append({
                "代码": basic_info.get("code", "-"),
                "名称": basic_info.get("name", "-"),
                "当前价格": price_data.get("current_price", 0),
                "涨跌幅": price_data.get("change_percent", 0),
                "PE": price_data.get("pe", 0) if price_data.get("pe") else None,
                "PB": price_data.get("pb", 0) if price_data.get("pb") else None,
                "ROE(%)": round(roe, 2),
                "自由现金流(亿元)": round(fcf / 100000000, 2),
                "资产负债率(%)": round(debt_ratio, 2),
                "净利润增长率(%)": round(avg_growth, 2)
            })

        # 显示对比表格
        st.markdown("### 📊 对比表格")
        compare_df = pd.DataFrame(comparison_data)
        st.dataframe(
            compare_df.style.format({
                "当前价格": "¥{:.2f}",
                "涨跌幅": "{:.2f}%",
                "PE": "{:.2f}" if compare_df["PE"].notna().any() else None,
                "PB": "{:.2f}" if compare_df["PB"].notna().any() else None,
                "ROE(%)": "{:.2f}",
                "自由现金流(亿元)": "{:.2f}",
                "资产负债率(%)": "{:.2f}",
                "净利润增长率(%)": "{:.2f}%"
            }),
            use_container_width=True,
            height=400
        )

        # ROE 对比图
        st.markdown("### 📈 ROE 对比")
        fig_roe = go.Figure()
        fig_roe.add_trace(go.Bar(
            x=compare_df["名称"],
            y=compare_df["ROE(%)"],
            name="ROE",
            marker_color="#1890ff"
        ))
        fig_roe.update_layout(
            title="ROE 对比",
            xaxis_title="股票",
            yaxis_title="ROE (%)",
            height=400
        )
        st.plotly_chart(fig_roe, use_container_width=True)

        # 自由现金流对比图
        st.markdown("### 💵 自由现金流对比")
        colors = ["#52c41a" if x >= 0 else "#ff4d4f" for x in compare_df["自由现金流(亿元)"]]
        fig_fcf = go.Figure()
        fig_fcf.add_trace(go.Bar(
            x=compare_df["名称"],
            y=compare_df["自由现金流(亿元)"],
            name="自由现金流",
            marker_color=colors
        ))
        fig_fcf.update_layout(
            title="自由现金流对比",
            xaxis_title="股票",
            yaxis_title="金额（亿元）",
            height=400
        )
        st.plotly_chart(fig_fcf, use_container_width=True)

        # 资产负债率对比图
        st.markdown("### 📉 资产负债率对比")
        fig_debt = go.Figure()
        fig_debt.add_trace(go.Bar(
            x=compare_df["名称"],
            y=compare_df["资产负债率(%)"],
            name="资产负债率",
            marker_color="#faad14"
        ))
        fig_debt.update_layout(
            title="资产负债率对比",
            xaxis_title="股票",
            yaxis_title="资产负债率 (%)",
            height=400
        )
        st.plotly_chart(fig_debt, use_container_width=True)

        # 净利润增长率对比图
        st.markdown("### 📊 净利润增长率对比")
        growth_colors = ["#52c41a" if x >= 0 else "#ff4d4f" for x in compare_df["净利润增长率(%)"]]
        fig_growth = go.Figure()
        fig_growth.add_trace(go.Bar(
            x=compare_df["名称"],
            y=compare_df["净利润增长率(%)"],
            name="净利润增长率",
            marker_color=growth_colors
        ))
        fig_growth.update_layout(
            title="净利润增长率对比",
            xaxis_title="股票",
            yaxis_title="增长率 (%)",
            height=400
        )
        st.plotly_chart(fig_growth, use_container_width=True)

