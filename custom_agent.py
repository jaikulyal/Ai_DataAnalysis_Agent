import re
import pandas as pd
import matplotlib.pyplot as plt

# 🔥 LOAD DATA (FIXED PATH FOR DEPLOY)
LIMIT = 5000
df = pd.read_csv("final_sales.csv", nrows=LIMIT)


# 🔥 CLEAN DATA
def clean_data(df):

    for col in ['city', 'category', 'brand']:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.lower()

    if 'price' in df.columns:
        df['price'] = pd.to_numeric(df['price'], errors='coerce')

    df = df.dropna(subset=['price'])

    if 'event_time' in df.columns:
        df['event_time'] = pd.to_datetime(df['event_time'], errors='coerce')

    return df


df = clean_data(df)


# 🔥 QUERY PREPROCESS
def preprocess_query(user_query):
    q = user_query.lower()

    synonyms = {
        "best": "top",
        "highest": "top",
        "most": "top",
        "worst": "bottom",
        "lowest": "bottom",
        "least": "bottom",
        "vs": "compare",
        "versus": "compare",
        "trend": "over time",
        "growth": "over time",
        "sales": "price"
    }

    for key, value in synonyms.items():
        q = q.replace(key, value)

    return q


# 🔥 EXTRACT NUMBER
def extract_top_n(q):
    match = re.search(r'\d+', q)
    return int(match.group()) if match else 5


# 🔥 RULE ENGINE (MAIN LOGIC)
def rule_based_code(user_query):

    q = preprocess_query(user_query)

    cities_list = ["delhi", "mumbai", "bangalore", "chennai", "hyderabad", "kolkata"]

    detected_city = None
    for c in cities_list:
        if c in q:
            detected_city = c
            break

    # 🔥 CATEGORY DETECTION
    categories = df['category'].unique().tolist()
    detected_category = None
    for cat in categories:
        if cat in q:
            detected_category = cat
            break

    # 🔥 BRAND DETECTION (MULTI)
    brands = df['brand'].unique().tolist()
    detected_brands = []
    for b in brands:
        if b in q:
            detected_brands.append(b)

    # 🔥 TOP BRANDS
    if "top" in q and "brand" in q:
        top_n = extract_top_n(q)

        if detected_city:
            return f"df[df['city']=='{detected_city}'].groupby('brand')['price'].sum().sort_values(ascending=False).head({top_n})"
        else:
            return f"df.groupby('brand')['price'].sum().sort_values(ascending=False).head({top_n})"

    # 🔥 BOTTOM BRANDS
    elif "bottom" in q and "brand" in q:
        top_n = extract_top_n(q)

        if detected_city:
            return f"df[df['city']=='{detected_city}'].groupby('brand')['price'].sum().sort_values().head({top_n})"
        else:
            return f"df.groupby('brand')['price'].sum().sort_values().head({top_n})"

    # 🔥 BRAND SALES (MULTI BRAND)
    elif "brand" in q and "price" in q:

        if detected_brands and detected_city:
            return f"df[(df['brand'].isin({detected_brands})) & (df['city']=='{detected_city}')].groupby('brand')['price'].sum()"

        elif detected_brands:
            return f"df[df['brand'].isin({detected_brands})].groupby('brand')['price'].sum()"

    # 🔥 FILTER: sales > value
    elif "more than" in q or "greater than" in q:

        match = re.search(r'\d+', q)
        value = int(match.group()) if match else 0

        return f"df.groupby('brand')['price'].sum().loc[lambda x: x > {value}]"

    # 🔥 PIE / DISTRIBUTION
    elif "pie" in q or "distribution" in q or "share" in q:

        top_n = extract_top_n(q)

        if detected_city:
            return f"df[df['city']=='{detected_city}'].groupby('category')['price'].sum().sort_values(ascending=False).head({top_n})"
        else:
            return f"df.groupby('category')['price'].sum().sort_values(ascending=False).head({top_n})"

    # 🔥 COMPARE
    elif "compare" in q:
        cities = [c for c in cities_list if c in q]

        if len(cities) >= 2:
            return f"df[df['city'].isin({cities})].groupby('city')['price'].sum()"

    # 🔥 TOP CATEGORY
    elif "top" in q and ("category" in q or "product" in q):
        return "df.groupby('category')['price'].sum().sort_values(ascending=False).head(1)"

    return None


# 🔥 MAIN FUNCTION
def run_query(user_query):

    code = rule_based_code(user_query)

    # ❌ LLM REMOVED FOR DEPLOY
    if code is None:
        return "Query not supported yet (AI disabled in cloud version)", None

    print("\n🧠 Generated Code:\n", code)

    try:
        result = eval(code)

        if result is None:
            return "Could not understand query", None

        if isinstance(result, (pd.DataFrame, pd.Series)) and result.empty:
            return "No data found for this query", None

        # 🔥 DASHBOARD
        if "compare" in user_query.lower():
            figs = []

            fig1, ax1 = plt.subplots()
            df.groupby('city')['price'].sum().plot(kind='bar', ax=ax1)
            ax1.set_title("Sales by City")
            figs.append(fig1)

            if 'event_time' in df.columns:
                fig2, ax2 = plt.subplots()
                df.sort_values('event_time').groupby('event_time')['price'].sum().plot(ax=ax2)
                ax2.set_title("Sales Over Time")
                figs.append(fig2)

            fig3, ax3 = plt.subplots()
            df.groupby('category')['price'].sum().head(5).plot(kind='pie', ax=ax3, autopct='%1.1f%%')
            ax3.set_title("Category Share")
            figs.append(fig3)

            return result, figs

        # 🔥 SINGLE CHART
        fig = None

        if hasattr(result, "plot"):
            fig, ax = plt.subplots()

            if isinstance(result, pd.Series):

                if "pie" in user_query.lower():
                    result.plot(kind="pie", autopct='%1.1f%%', ax=ax)
                    ax.set_ylabel("")

                elif "top" in user_query.lower():
                    result.plot(kind="bar", ax=ax)

                else:
                    result.plot(kind="line", ax=ax)

            elif isinstance(result, pd.DataFrame) and len(result.columns) == 2:
                result.plot(kind="bar", x=result.columns[0], y=result.columns[1], ax=ax)

            else:
                result.plot(ax=ax)

            plt.xticks(rotation=45)
            plt.tight_layout()

        return result, fig

    except Exception as e:
        return f"Error executing code: {e}", None