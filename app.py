import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

import charts
import chatbot
import filters
import gallery_charts

FOLDER = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(FOLDER, "assets", "logo.png")
ICON = os.path.join(FOLDER, "assets", "icon.png")

st.set_page_config(page_title="AI Models Dashboard", page_icon=ICON, layout="wide")
st.logo(LOGO, icon_image=ICON, size="large")


@st.cache_data
def get_default_data():
    return filters.load_data()


@st.cache_data
def get_clean_data(raw):
    return filters.clean_data(raw)


def short(number):
    if pd.isna(number):
        return "-"
    if number >= 1e12:
        return f"{number / 1e12:.1f} trillion"
    if number >= 1e9:
        return f"{number / 1e9:.1f} billion"
    if number >= 1e6:
        return f"{number / 1e6:.1f} million"
    if number >= 1e4:
        return f"{number / 1e3:.1f} thousand"
    if number == int(number):
        return f"{int(number):,}"
    return f"{number:,.2f}"


def power_label(power):
    return short(10 ** power).replace(".0 ", " ")


def cat_label(name):
    if name == "All":
        return "All"
    return f"{name} ({cat_counts[name]})"


def multi_label(name):
    return f"{name} ({multi_counts[name]})"


def choose(label, options, preferred, number=0):
    default = filters.pick(options, preferred, number)
    if default is None:
        return None
    return st.selectbox(label, options, index=options.index(default))


def clear_filters():
    for key in list(st.session_state.keys()):
        if key.startswith("f_"):
            del st.session_state[key]


def remove_default():
    st.session_state["use_default"] = False
    clear_filters()


def add_default():
    st.session_state["use_default"] = True
    clear_filters()


def new_upload():
    st.session_state["use_default"] = False
    clear_filters()


def reset_filters():
    for key in st.session_state["defaults"]:
        st.session_state[key] = st.session_state["defaults"][key]


def card(title, value, note):
    kpi_lines.append(title + ": " + str(value) + " (" + note + ")")
    with st.container(border=True):
        st.metric(title, value)
        st.caption(note)


def show(title, chart_function):
    st.markdown("**" + title + "**")
    try:
        fig = chart_function(fdf, c)
        st.pyplot(fig)
    except Exception:
        st.info("This chart can't be drawn with this data (for example, it needs a date column) or with these filters.")
    plt.close("all")


st.markdown("""
<style>
[data-testid="stHeader"] { background: #FFFFFF; }
[data-testid="stMainMenu"], [data-testid="stAppDeployButton"] { display: none; }
[data-testid="stMainBlockContainer"] { padding-top: 3.5rem; }
[data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
[data-testid="stMain"] img { max-width: min(760px, 100%) !important; height: auto !important; margin: 0 auto; display: block; }
[data-testid="stColumn"] { min-width: min(400px, 100%); }
.st-key-cards [data-testid="stColumn"] { min-width: min(220px, 100%); }
.st-key-picker [data-testid="stColumn"] { min-width: min(220px, 100%); }
[data-testid="stMetricValue"] div { font-size: clamp(1.4rem, 2.6vw, 2.2rem); white-space: normal; }
[data-testid="stMetricLabel"] p { white-space: normal; }
[data-testid="stSidebarUserContent"] { padding-bottom: 5rem; }
.st-key-chat_icon { position: fixed; bottom: 1rem; left: 1rem; z-index: 999992; width: auto; }
@media (max-width: 768px) { .st-key-chat_icon { z-index: 100; } }
.st-key-chat_icon button { width: 3.2rem; height: 3.2rem; border-radius: 50%; font-size: 1.5rem; padding: 0; background: #0072B2; border: none; box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3); }
.st-key-chat_icon button [aria-hidden="true"] { display: none; }
.st-key-chat_icon button p { font-size: 1.6rem; line-height: 1; }
.st-key-chat_icon button > div { justify-content: center; }
.st-key-chat_icon button:hover, .st-key-chat_icon button:focus, .st-key-chat_icon button[aria-expanded="true"] { background: #0072B2 !important; border: none !important; }
@media (max-height: 560px) { .st-key-chat_messages { height: 130px !important; } }
[data-testid="stPopoverBody"] { width: min(380px, calc(100vw - 2rem)) !important; max-width: calc(100vw - 2rem) !important; }
</style>
""", unsafe_allow_html=True)

if "use_default" not in st.session_state:
    st.session_state["use_default"] = True

default_raw, default_name = get_default_data()

st.sidebar.title("Dataset")
uploaded = st.sidebar.file_uploader("Upload a CSV file", type="csv", on_change=new_upload)
if uploaded is None and st.session_state["use_default"]:
    with st.sidebar.container(border=True):
        st.markdown("📄 **" + default_name + "**")
        st.caption("Default dataset (Epoch AI)")
        st.button("Remove file", on_click=remove_default)
elif uploaded is None:
    st.sidebar.button("Load the default file again", on_click=add_default)

if uploaded is None and not st.session_state["use_default"]:
    st.title("🤖 AI Models Dashboard", anchor=False)
    st.info("No dataset is loaded. Upload a CSV file in the sidebar, "
            "or press **Load the default file again**.")
    st.stop()

st.sidebar.title("Filters")
st.sidebar.caption("All cards and charts update when you change a filter.")
filter_box = st.sidebar.container()
settings_box = st.sidebar.expander("Column settings")

if uploaded is None:
    raw = default_raw
    file_name = default_name
else:
    try:
        raw = pd.read_csv(uploaded, low_memory=False, encoding_errors="replace")
        if len(raw.columns) == 1:
            uploaded.seek(0)
            raw = pd.read_csv(uploaded, sep=";", low_memory=False, encoding_errors="replace")
        file_name = uploaded.name
    except Exception:
        st.error("This file could not be read as a CSV. Please upload a different file.")
        st.stop()

if len(raw) < 2 or len(raw.columns) < 2:
    st.error("This file needs at least 2 rows and 2 columns. Please upload a different file.")
    st.stop()

df, steps = get_clean_data(raw)
numbers, categories, long_lists, dates, texts = filters.column_types(df)

with settings_box:
    st.caption("Choose which columns the filters and charts use.")
    date_col = choose("Date column", dates, ["Publication date"])
    cat_col = choose("Main category", categories, ["Domain (grouped)"])
    cat2 = choose("Second category", categories, ["Open model weights?"], 1)
    pie_col = choose("Pie chart category", categories, ["Model accessibility"], 2)
    group_col = choose("Area chart groups", categories, ["Organization categorization (grouped)"], 3)
    if len(long_lists) > 0:
        multi_col = choose("Multi-select column", long_lists, ["Country (of organization) (grouped)"])
    else:
        multi_col = choose("Multi-select column", categories, [], 1)
    num_col = choose("Main number", numbers, ["Parameters (log10)"])
    num2 = choose("Second number", numbers, ["Training compute (FLOP) (log10)"], 1)
    if len(long_lists + texts) > 0:
        org_col = choose("Bar chart column", long_lists + texts, ["Organization"])
    else:
        org_col = choose("Bar chart column", categories, [])

search_cols = []
for col in ["Model", "Organization", "Task", "Abstract"]:
    if col in texts:
        search_cols.append(col)
if len(search_cols) == 0:
    search_cols = texts[:3]

defaults = {}
with filter_box:
    if date_col:
        years = df[date_col].dt.year
        first_year = int(years.min())
        last_year = int(years.max())
        key = "f_years_" + date_col
        defaults[key] = (first_year, last_year)
        if first_year < last_year:
            year_range = st.slider("Year range", first_year, last_year, (first_year, last_year), key=key)
        else:
            year_range = (first_year, last_year)

    if cat_col:
        cat_counts = df[cat_col].value_counts()
        key = "f_cat_" + cat_col
        defaults[key] = "All"
        cat_value = st.selectbox(cat_col, ["All"] + list(cat_counts.index), format_func=cat_label, key=key)

    if multi_col:
        multi_counts = df[multi_col].value_counts()
        key = "f_multi_" + multi_col
        defaults[key] = []
        multi_values = st.multiselect(multi_col, list(multi_counts.index), format_func=multi_label,
                                      placeholder="All (pick one or more)", key=key)

    if num_col:
        key = "f_num_" + num_col
        if num_col.endswith("(log10)"):
            low = int(np.floor(df[num_col].min()))
            high = int(np.ceil(df[num_col].max()))
            defaults[key] = (low, high)
            num_range = st.select_slider(num_col.replace(" (log10)", ""), options=list(range(low, high + 1)),
                                         value=(low, high), format_func=power_label, key=key)
        else:
            low = float(df[num_col].min())
            high = float(df[num_col].max())
            defaults[key] = (low, high)
            if low < high:
                num_range = st.slider(num_col, low, high, (low, high), key=key)
            else:
                num_range = (low, high)
        st.caption("Records with no value are hidden when you move this slider.")

    defaults["f_search"] = ""
    search = st.text_input("🔍 Search", placeholder="e.g. GPT, robot, Google", key="f_search")

    st.session_state["defaults"] = defaults
    st.button("🔄 Reset all filters", on_click=reset_filters, type="primary", width="stretch", key="reset")

fdf = df
active_filters = []
if date_col and year_range != defaults["f_years_" + date_col]:
    fdf = filters.filter_years(fdf, date_col, year_range[0], year_range[1])
    active_filters.append(f"Year range: {year_range[0]} to {year_range[1]}")
if cat_col:
    fdf = filters.filter_category(fdf, cat_col, cat_value)
    if cat_value != "All":
        active_filters.append(f"{cat_col} = {cat_value}")
if multi_col:
    fdf = filters.filter_many(fdf, multi_col, multi_values)
    if len(multi_values) > 0:
        active_filters.append(f"{multi_col} is one of: " + ", ".join(multi_values))
if num_col and num_range != defaults["f_num_" + num_col]:
    fdf = filters.filter_range(fdf, num_col, num_range[0], num_range[1])
    if num_col.endswith("(log10)"):
        active_filters.append(f"{num_col.replace(' (log10)', '')} between {power_label(num_range[0])} and {power_label(num_range[1])}")
    else:
        active_filters.append(f"{num_col} between {num_range[0]} and {num_range[1]}")
fdf = filters.filter_search(fdf, search_cols, search)
if search != "":
    active_filters.append("Search text: " + search)

kpi_lines = []

if "chat_count" not in st.session_state:
    st.session_state["chat_count"] = 0

data_id = file_name + str(raw.shape)
if st.session_state.get("chat_data") != data_id:
    st.session_state["chat"] = []
    st.session_state["chat_data"] = data_id

heat_cols = []
for col in numbers:
    if "(log10)" in col or col == "Year":
        heat_cols.append(col)
if len(heat_cols) < 2:
    heat_cols = numbers

funnel_cols = []
for col in ["Parameters", "Training compute (FLOP)", "Hardware quantity", "Training time (hours)"]:
    if col in numbers:
        funnel_cols.append(col)
if len(funnel_cols) == 0:
    funnel_cols = numbers[:4]

pair_cols = []
for col in ["Year", num_col, num2]:
    if col in numbers and col not in pair_cols:
        pair_cols.append(col)

country_col = None
if multi_col and "country" in multi_col.lower():
    country_col = multi_col.replace(" (grouped)", "")

c = {
    "date": date_col,
    "cat": cat_col,
    "cat2": cat2,
    "pie": pie_col,
    "group": group_col,
    "multi": multi_col,
    "num": num_col,
    "num2": num2,
    "org": org_col,
    "heat": heat_cols[:6],
    "funnel": funnel_cols,
    "pair": pair_cols,
    "country": country_col,
}

if uploaded is None:
    st.title("🤖 AI Models Dashboard", anchor=False)
    st.write("How have AI models grown since the 1950s, who builds them, and how open are they? "
             "This dashboard explores **Epoch AI's database of notable AI models**.")
    st.caption("Data: " + file_name + " · Source: Epoch AI (epoch.ai/data/ai-models) · Licence: CC BY 4.0")
else:
    st.title("Dashboard: " + file_name, anchor=False)
    st.write("You uploaded your own CSV file. The app found the columns by itself.")
st.caption("Filters are in the sidebar. Use the arrow at the top left to open or close it.")

if len(fdf) == 0:
    st.warning("No records match these filters. Press **Reset all filters**.")
    st.stop()

kpi_col = num_col
if num_col and num_col.replace(" (log10)", "") in df.columns:
    kpi_col = num_col.replace(" (log10)", "")
name_col = df.columns[0]

card_box = st.container(key="cards")
row = card_box.columns(3)
with row[0]:
    card("Records shown", f"{len(fdf):,}", f"out of {len(df):,} records")
if kpi_col:
    values = fdf[kpi_col].dropna()
    with row[1]:
        card("Median " + kpi_col, short(values.median()), f"{len(values):,} records have a value")
if cat_col:
    with row[2]:
        card("Most common " + cat_col, str(fdf[cat_col].value_counts().index[0]),
             f"{fdf[cat_col].nunique()} different values shown")

row = card_box.columns(3)
if kpi_col and len(values) > 0:
    with row[0]:
        card("Highest " + kpi_col, short(values.max()), str(fdf.loc[values.idxmax(), name_col]))
    with row[1]:
        card("Lowest " + kpi_col, short(values.min()), str(fdf.loc[values.idxmin(), name_col]))
if date_col and fdf[date_col].notna().any():
    newest = fdf.loc[fdf[date_col].idxmax()]
    with row[2]:
        card("Newest record", newest[date_col].strftime("%d %b %Y"), str(newest[name_col]))

num2_raw = num2
if num2 and num2.replace(" (log10)", "") in df.columns:
    num2_raw = num2.replace(" (log10)", "")

if uploaded is None:
    source = "Epoch AI, epoch.ai/data/ai-models, licence CC BY 4.0"
else:
    source = "A CSV file uploaded by the user"

info = {
    "file_name": file_name,
    "source": source,
    "total": len(df),
    "filters": active_filters,
    "numbers": numbers,
    "categories": categories,
    "long_lists": long_lists,
    "dates": dates,
    "texts": texts,
    "kpis": kpi_lines,
    "date_col": date_col,
    "cat_col": cat_col,
    "multi_col": multi_col,
    "name_col": name_col,
    "kpi_col": kpi_col,
    "num2_raw": num2_raw,
    "sample_cols": [name_col, date_col, cat_col, cat2, multi_col, org_col, kpi_col, num2_raw],
    "charts": ["Pie chart", "Count plot", "Histogram", "Violin plot", "Box plot", "Bar chart", "Line chart",
               "Area chart", "Scatter plot", "Heatmap", "Bubble chart", "Pair plot", "Funnel chart",
               "Map (if the data has countries)", "More chart types (gallery, user picks one)", "Data table"],
}
chatbot.chat_icon(fdf, info)

with st.expander("How the data was cleaned"):
    st.write(f"Raw file: **{raw.shape[0]:,} rows and {raw.shape[1]} columns**. "
             f"After cleaning: **{df.shape[0]:,} rows and {df.shape[1]} columns**.")
    st.dataframe(steps, hide_index=True)
    st.write("Columns ending in **(log10)** use a log scale: "
             "6 = one million, 9 = one billion, 12 = one trillion.")

st.header("1. What is in the data?", anchor=False)
left, right = st.columns(2)
with left:
    show("Pie chart", charts.pie_chart)
with right:
    show("Count plot", charts.count_plot)

st.header("2. How are the numbers spread out?", anchor=False)
left, right = st.columns(2)
with left:
    show("Histogram", charts.histogram)
with right:
    show("Violin plot", charts.violin_plot)

st.header("3. Comparing groups", anchor=False)
left, right = st.columns(2)
with left:
    show("Box plot", charts.box_plot)
with right:
    show("Bar chart", charts.bar_chart)

st.header("4. How has it changed over time?", anchor=False)
left, right = st.columns(2)
with left:
    show("Line chart", charts.line_chart)
with right:
    show("Area chart", charts.area_chart)

st.header("5. How are the numbers related?", anchor=False)
left, right = st.columns(2)
with left:
    show("Scatter plot", charts.scatter_plot)
    if num_col and num2:
        st.caption(f"Correlation: {fdf[num_col].corr(fdf[num2]):.2f} (1 = move together, 0 = no link)")
with right:
    show("Heatmap", charts.heatmap)

st.header("6. Bonus charts", anchor=False)
left, right = st.columns(2)
with left:
    show("Bubble chart", charts.bubble_chart)
with right:
    show("Pair plot", charts.pair_plot)
show("Funnel chart", charts.funnel_chart)
if country_col:
    st.markdown("**Map (needs internet)**")
    try:
        st.plotly_chart(charts.country_map(fdf, c))
    except Exception:
        st.info("Not enough data for the map. Try other filters.")

st.header("7. More chart types", anchor=False)
st.write("Pick a group and a chart type. These charts use the same filtered data.")
left, middle, right = st.container(key="picker").columns(3)
with left:
    role = st.selectbox("Chart group", list(gallery_charts.GALLERY.keys()), key="g_role")
chart_names = list(gallery_charts.GALLERY[role].keys())
with middle:
    chart_name = st.selectbox("Chart type", chart_names)
with right:
    st.write("")
    show_all = st.toggle("Show all charts", key="g_all")

if show_all:
    for i in range(0, len(chart_names), 2):
        row = st.columns(2)
        with row[0]:
            show(chart_names[i], gallery_charts.GALLERY[role][chart_names[i]])
        if i + 1 < len(chart_names):
            with row[1]:
                show(chart_names[i + 1], gallery_charts.GALLERY[role][chart_names[i + 1]])
else:
    left, right = st.columns([3, 1])
    with left:
        show(chart_name, gallery_charts.GALLERY[role][chart_name])

st.header("8. The filtered data", anchor=False)
date_format = {}
for col in dates:
    date_format[col] = st.column_config.DateColumn(col, format="YYYY-MM-DD")
st.dataframe(fdf, hide_index=True, height=300, column_config=date_format)
st.download_button("Download filtered data (CSV)", fdf.to_csv(index=False), "filtered_data.csv")

st.divider()
st.caption("Ahmad Ali · SAP 70181056 · BS Robotics & AI, Section B · Exploratory Data Analysis")
