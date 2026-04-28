import streamlit as st
import pandas as pd
from custom_agent import run_query

# 🔥 PAGE CONFIG
st.set_page_config(page_title="AI Data Agent", layout="wide")

st.title("📊 AI Data Analysis Agent")
st.write("Ask questions about your data in natural language")

# 🔥 INPUT
query = st.text_input("🔍 Enter your query")

if st.button("Run Analysis"):

    if not query.strip():
        st.warning("⚠️ Please enter a query")

    else:
        st.write(f"💬 You asked: {query}")
        st.write("### 🧠 Processing...")

        result, fig = run_query(query)

        # 🔥 LAYOUT (TABLE + CHART SIDE BY SIDE)
        col1, col2 = st.columns(2)

        # =======================
        # 📊 RESULT SECTION
        # =======================
        with col1:
            st.write("### 📊 Result")

            if isinstance(result, str):
                st.error(result)

            elif isinstance(result, pd.Series):
                st.dataframe(result.reset_index(), use_container_width=True)

                csv = result.reset_index().to_csv(index=False).encode("utf-8")
                st.download_button("⬇️ Download CSV", csv, "analysis.csv")

            elif isinstance(result, pd.DataFrame):
                st.dataframe(result, use_container_width=True)

                csv = result.to_csv(index=False).encode("utf-8")
                st.download_button("⬇️ Download CSV", csv, "analysis.csv")

            else:
                st.write(result)

        # =======================
        # 📈 CHART SECTION
        # =======================
        with col2:
            st.write("### 📈 Visualization")

            if fig is not None:

                # 🔥 MULTIPLE CHARTS (DASHBOARD)
                if isinstance(fig, list):
                    for i, f in enumerate(fig):
                        st.pyplot(f)

                # 🔥 SINGLE CHART
                else:
                    st.pyplot(fig)

            else:
                st.info("No chart available")