import pandas as pd
import seaborn as sns
import squarify

from charts import COLORS, new_chart, top, wrap


def median_line(df, c):
    medians = df.groupby(df[c["date"]].dt.year)[c["num"]].median()
    fig, ax = new_chart("Median " + c["num"] + " per year")
    ax.plot(medians.index, medians.values, marker="o", markersize=3, color=COLORS[0])
    ax.set_xlabel("Year")
    ax.set_ylabel("Median " + c["num"])
    ax.locator_params(axis="x", integer=True)
    return fig


def bar_over_time(df, c):
    counts = df.groupby(df[c["date"]].dt.year).size().tail(15)
    fig, ax = new_chart("Records per year (last 15 years)")
    ax.bar(counts.index, counts.values, color=COLORS[0])
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of records")
    ax.locator_params(axis="x", integer=True)
    return fig


def box_over_time(df, c):
    years = df[c["date"]].dt.year
    data = df[years >= years.max() - 9]
    fig, ax = new_chart(c["num"] + " per year (last 10 years)")
    sns.boxplot(x=data[c["date"]].dt.year, y=data[c["num"]], color=COLORS[4], ax=ax)
    ax.set_xlabel("Year")
    return fig


def lines_by_group(df, c):
    data = top(df, c["cat2"])
    years = data[c["date"]].dt.year
    data = data[years >= years.max() - 14]
    fig, ax = new_chart("Median " + c["num"] + " per year, one line per group")
    sns.lineplot(x=data[c["date"]].dt.year, y=data[c["num"]], hue=data[c["cat2"]],
                 estimator="median", errorbar=None, ax=ax)
    ax.set_xlabel("Year")
    ax.locator_params(axis="x", integer=True)
    return fig


def doughnut(df, c):
    counts = df[c["cat2"]].value_counts()
    if len(counts) > 6:
        other = counts[5:].sum()
        counts = counts[:5]
        counts["Other"] = other
    fig, ax = new_chart("Doughnut chart: " + c["cat2"])
    ax.pie(counts, autopct="%1.0f%%", colors=COLORS, wedgeprops={"width": 0.4}, pctdistance=0.8)
    ax.legend(counts.index, loc="center left", bbox_to_anchor=(1, 0.5))
    return fig


def stacked_bar(df, c):
    data = top(df, c["cat"])
    years = data[c["date"]].dt.year
    data = data[years >= years.max() - 9]
    table = pd.crosstab(data[c["date"]].dt.year, data[c["cat"]])
    fig, ax = new_chart("Records per year by " + c["cat"] + " (stacked)")
    table.plot.bar(stacked=True, ax=ax, color=COLORS)
    ax.legend(fontsize=8)
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of records")
    return fig


def stacked_area_percent(df, c):
    data = top(df, c["cat2"])
    years = data[c["date"]].dt.year
    data = data[years >= years.max() - 25]
    table = pd.crosstab(data[c["date"]].dt.year, data[c["cat2"]], normalize="index") * 100
    fig, ax = new_chart("Share of " + c["cat2"] + " each year (100% area)")
    table.plot.area(ax=ax, color=COLORS)
    ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(1, 0.5))
    ax.set_xlabel("Year")
    ax.locator_params(axis="x", integer=True)
    ax.set_ylabel("Percent")
    return fig


def treemap(df, c):
    counts = df[c["org"]].value_counts().head(12)
    fig, ax = new_chart("Treemap: top 12 " + c["org"])
    squarify.plot(sizes=counts.values, label=counts.index, color=COLORS + COLORS, alpha=0.8,
                  text_kwargs={"fontsize": 7}, ax=ax)
    ax.axis("off")
    return fig


def density_curve(df, c):
    fig, ax = new_chart("Density curve of " + c["num"])
    data = top(df.dropna(subset=[c["num"]]), c["cat2"], 4)
    sns.kdeplot(data=data, x=c["num"], hue=c["cat2"], fill=True, common_norm=False, ax=ax)
    return fig


def letter_value(df, c):
    data = top(df.dropna(subset=[c["num"]]), c["cat"])
    fig, ax = new_chart("Letter-value plot: " + c["num"])
    sns.boxenplot(data=data, x=c["num"], y=c["cat"], color=COLORS[4], ax=ax)
    ax.set_ylabel(wrap(c["cat"], 25))
    return fig


def rug_plot(df, c):
    fig, ax = new_chart("Rug plot of " + c["num"])
    sns.kdeplot(data=df, x=c["num"], color=COLORS[0], ax=ax)
    sns.rugplot(data=df, x=c["num"], color=COLORS[5], alpha=0.3, ax=ax)
    return fig


def strip_plot(df, c):
    data = top(df.dropna(subset=[c["num"]]), c["cat"])
    fig, ax = new_chart("Strip plot: " + c["num"] + " by " + c["cat"])
    sns.stripplot(data=data, x=c["num"], y=c["cat"], alpha=0.4, size=3, ax=ax)
    ax.set_ylabel(wrap(c["cat"], 25))
    return fig


def swarm_plot(df, c):
    data = top(df.dropna(subset=[c["num"]]), c["cat2"])
    data = data.sample(min(len(data), 300), random_state=1)
    fig, ax = new_chart("Swarm plot: " + c["num"] + " (300 records)")
    sns.swarmplot(data=data, x=c["cat2"], y=c["num"], size=3, ax=ax)
    return fig


def grouped_bar(df, c):
    data = top(top(df, c["cat"]), c["cat2"])
    fig, ax = new_chart(c["cat"] + " split by " + c["cat2"])
    sns.countplot(data=data, y=c["cat"], hue=c["cat2"], ax=ax)
    ax.legend(fontsize=8)
    ax.set_xlabel("Number of records")
    ax.set_ylabel(wrap(c["cat"], 25))
    return fig


def lollipop(df, c):
    medians = top(df, c["cat"], 8).groupby(c["cat"])[c["num"]].median().sort_values()
    fig, ax = new_chart("Median " + c["num"] + " by " + c["cat"] + " (lollipop)")
    ax.hlines(medians.index, medians.min() - 1, medians.values, color="grey")
    ax.plot(medians.values, medians.index, "o", markersize=8, color=COLORS[0])
    ax.set_xlabel("Median " + c["num"])
    ax.set_ylabel(wrap(c["cat"], 25))
    return fig


def dot_plot(df, c):
    data = top(top(df.dropna(subset=[c["num"]]), c["cat"]), c["cat2"], 3)
    fig, ax = new_chart("Median " + c["num"] + " (dot plot)")
    sns.pointplot(data=data, x=c["num"], y=c["cat"], hue=c["cat2"],
                  estimator="median", errorbar=None, linestyle="none", ax=ax)
    ax.legend(fontsize=8)
    ax.set_xlabel("Median " + c["num"])
    ax.set_ylabel(wrap(c["cat"], 25))
    return fig


def count_heatmap(df, c):
    data = top(df, c["cat"], 7)
    years = data[c["date"]].dt.year
    data = data[years >= years.max() - 11]
    table = pd.crosstab(data[c["cat"]], data[c["date"]].dt.year)
    fig, ax = new_chart("Records by " + c["cat"] + " and year (heatmap)")
    sns.heatmap(table, annot=True, fmt="d", cmap="Blues", annot_kws={"size": 7}, ax=ax)
    ax.tick_params(axis="x", rotation=45)
    ax.set_xlabel("Year")
    ax.set_ylabel(wrap(c["cat"], 25))
    return fig


def hexbin(df, c):
    data = df.dropna(subset=[c["num"], c["num2"]])
    fig, ax = new_chart("2-D density (hexbin)")
    ax.hexbin(data[c["num"]], data[c["num2"]], gridsize=25, cmap="Blues", mincnt=1)
    ax.set_xlabel(c["num"])
    ax.set_ylabel(c["num2"])
    return fig


def dual_axis(df, c):
    years = df[c["date"]].dt.year
    data = df[years >= years.max() - 20]
    counts = data.groupby(data[c["date"]].dt.year).size()
    medians = data.groupby(data[c["date"]].dt.year)[c["num2"]].median()
    fig, ax = new_chart("Records (bars) and median " + c["num2"] + " (line)")
    ax.bar(counts.index, counts.values, color=COLORS[4])
    ax.set_xlabel("Year")
    ax.set_ylabel("Records")
    ax2 = ax.twinx()
    ax2.plot(medians.index, medians.values, color=COLORS[5], marker="o")
    ax2.set_ylabel("Median " + c["num2"])
    ax2.grid(False)
    return fig


GALLERY = {
    "Change over time": {
        "Line chart (median per year)": median_line,
        "Bar chart (over time)": bar_over_time,
        "Box plot (over time)": box_over_time,
        "Line chart (one line per group)": lines_by_group,
    },
    "Part-to-whole": {
        "Doughnut chart": doughnut,
        "Stacked bar chart": stacked_bar,
        "Stacked area chart (100%)": stacked_area_percent,
        "Treemap": treemap,
    },
    "Distribution": {
        "Density curve": density_curve,
        "Letter-value plot": letter_value,
        "Rug plot": rug_plot,
        "Strip plot": strip_plot,
        "Swarm plot": swarm_plot,
    },
    "Comparing groups": {
        "Grouped bar chart": grouped_bar,
        "Lollipop chart": lollipop,
        "Dot plot": dot_plot,
    },
    "Relationships": {
        "Heatmap of counts": count_heatmap,
        "2-D density (hexbin)": hexbin,
        "Dual-axis chart": dual_axis,
    },
}
