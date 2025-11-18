import streamlit as st
from pages import stock_detail, stock_compare

# 页面配置
st.set_page_config(
    page_title="股票看板",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 侧边栏导航
st.sidebar.title("📈 股票看板")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "选择功能",
    ["单股票分析", "多股票对比"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 使用说明")
st.sidebar.info(
    """
    1. **单股票分析**：输入股票代码查看详细财务指标
    2. **多股票对比**：输入多个股票代码进行横向对比
    """
)

# 根据选择显示对应页面
if page == "单股票分析":
    stock_detail.show()
elif page == "多股票对比":
    stock_compare.show()

