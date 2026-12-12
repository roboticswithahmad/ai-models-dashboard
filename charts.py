import textwrap

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns

COLORS = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9", "#D55E00", "#F0E442", "#999999"]
SIZE = (7, 4.5)

sns.set_theme(style="whitegrid", palette=COLORS)


def wrap(text, width=45):
    return textwrap.fill(text, width)


def new_chart(title, size=SIZE):
    fig, ax = plt.subplots(figsize=size, layout="constrained")
    ax.set_title(wrap(title), fontweight="bold")
    return fig, ax


def top(df, col, n=5):
    names = df[col].value_counts().index[:n]
    return df[df[col].isin(names)]


def pie_chart(df, c):
    counts = df[c["pie"]].value_counts()
    if len(counts) > 6:
        other = counts[5:].sum()
        counts = counts[:5]
        counts["Other"] = other
    fig, ax = new_chart("Share of each " + c["pie"])
    ax.pie(counts, autopct="%1.0f%%", colors=COLORS, startangle=90, pctdistance=0.75)
    ax.legend(counts.index, loc="center left", bbox_to_anchor=(1, 0.5), fontsize=9)
    return fig


def histogram(df, c):
    fig, ax = new_chart("How " + c["num"] + " is spread out")
    sns.histplot(data=df, x=c["num"], bins=30, color=COLORS[0], ax=ax)
    ax.set_ylabel("Number of records")
    return fig


def line_chart(df, c):
    per_year = df.groupby(df[c["date"]].dt.year).size()
    fig, ax = new_chart("Number of records per year")
    ax.plot(per_year.index, per_year.values, marker="o", markersize=3, color=COLORS[0])
    ax.set_xlabel("Year")
    ax.locator_params(axis="x", integer=True)
    ax.set_ylabel("Number of records")
    return fig


def bar_chart(df, c):
    counts = df[c["org"]].value_counts().head(10)
    fig, ax = new_chart("Top 10 " + c["org"] + " by number of records")
    sns.barplot(x=counts.values, y=counts.index, color=COLORS[0], ax=ax)
    ax.set_xlabel("Number of records")
    ax.set_ylabel(wrap(c["org"], 25))
    return fig


def scatter_plot(df, c):
    data = top(df.dropna(subset=[c["num"], c["num2"]]), c["cat"])
    fig, ax = new_chart(c["num2"] + " vs " + c["num"])
    sns.scatterplot(data=data, x=c["num"], y=c["num2"], hue=c["cat"], alpha=0.6, s=20, ax=ax)
    ax.legend(fontsize=8)
    return fig


def box_plot(df, c):
    data = top(df.dropna(subset=[c["num2"]]), c["cat"], 6)
    fig, ax = new_chart(c["num2"] + " by " + c["cat"])
    sns.boxplot(data=data, x=c["num2"], y=c["cat"], color=COLORS[4], ax=ax)
    ax.set_ylabel(wrap(c["cat"], 25))
    return fig


def heatmap(df, c):
    names = []
    for col in c["heat"]:
        names.append(wrap(col.replace(" (log10)", ""), 15))
    fig, ax = new_chart("Correlation between number columns")
    sns.heatmap(df[c["heat"]].corr(), annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1,
                xticklabels=names, yticklabels=names, annot_kws={"size": 9}, ax=ax)
    ax.tick_params(labelsize=8)
    return fig


def area_chart(df, c):
    data = top(df, c["group"])
    years = data[c["date"]].dt.year
    table = pd.crosstab(years, data[c["group"]]).cumsum()
    fig, ax = new_chart("Total records over time by " + c["group"])
    table.plot.area(ax=ax, color=COLORS[:len(table.columns)], alpha=0.8)
    ax.legend(fontsize=8, loc="upper left")
    ax.set_xlabel("Year")
    ax.locator_params(axis="x", integer=True)
    ax.set_ylabel("Total records so far")
    return fig


def count_plot(df, c):
    order = df[c["multi"]].value_counts().index[:8]
    fig, ax = new_chart("Number of records for each " + c["multi"])
    sns.countplot(data=df, y=c["multi"], order=order, color=COLORS[0], ax=ax)
    ax.set_xlabel("Number of records")
    ax.set_ylabel(wrap(c["multi"], 25))
    return fig


def violin_plot(df, c):
    data = top(df.dropna(subset=[c["num"]]), c["cat2"])
    fig, ax = new_chart(c["num"] + " by " + c["cat2"])
    sns.violinplot(data=data, x=c["cat2"], y=c["num"], color=COLORS[2], cut=0, ax=ax)
    return fig


def bubble_chart(df, c):
    data = top(df, c["cat"]).dropna(subset=[c["num"], c["num2"]])
    fig, ax = new_chart(c["num2"] + " over time (bubble size = " + c["num"] + ")")
    sns.scatterplot(x=data[c["date"]].dt.year, y=data[c["num2"]], size=data[c["num"]],
                    hue=data[c["cat"]], sizes=(10, 250), alpha=0.5, ax=ax)
    ax.legend(fontsize=7, loc="center left", bbox_to_anchor=(1, 0.5))
    ax.set_xlabel("Year")
    ax.set_ylabel(c["num2"])
    ax.locator_params(axis="x", integer=True)
    return fig


def funnel_chart(df, c):
    names = ["All records"]
    values = [len(df)]
    for col in c["funnel"]:
        names.append("Has " + col)
        values.append(df[col].notna().sum())
    fig, ax = new_chart("How many records have each value (funnel)", (12, 3.5))
    biggest = max(values)
    for i in range(len(names)):
        left = (biggest - values[i]) / 2
        ax.barh(names[i], values[i], left=left, color=COLORS[i % len(COLORS)])
        ax.text(biggest / 2, i, str(values[i]), ha="center", va="center", color="white", fontweight="bold")
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.set_xlabel("Number of records (written inside each bar)")
    return fig


def pair_plot(df, c):
    data = df[c["pair"]].dropna()
    data = data.sample(min(len(data), 300), random_state=1)
    grid = sns.pairplot(data, height=1.6, aspect=1.4, plot_kws={"s": 12, "alpha": 0.5})
    for ax in grid.axes.flat:
        ax.set_xlabel(wrap(ax.get_xlabel(), 18), fontsize=8)
        ax.set_ylabel(wrap(ax.get_ylabel(), 18), fontsize=8)
    grid.figure.suptitle("Pair plot of the main number columns", fontweight="bold")
    grid.figure.tight_layout()
    return grid.figure


def country_map(df, c):
    countries = df[c["country"]].dropna().str.split(", ").explode()
    counts = countries.value_counts().reset_index()
    counts.columns = ["Country", "Records"]
    fig = px.choropleth(counts, locations="Country", locationmode="country names", color="Records",
                        color_continuous_scale="Blues", title="Number of records per country")
    fig.update_geos(projection_type="natural earth")
    fig.update_layout(margin={"l": 0, "r": 0, "t": 40, "b": 0}, height=480,
                      coloraxis_colorbar={"orientation": "h", "y": -0.05, "thickness": 12})
    return fig
