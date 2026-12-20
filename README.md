# AI Models Dashboard

**Data Visualization Dashboard Project: Exploratory Data Analysis**
Ahmad Ali · SAP ID 70181056 · BS Robotics & AI, Section B · University of Lahore
Instructor: Ali Hassan Sherazi

An interactive Streamlit dashboard that explores **Epoch AI's database of notable AI models**
(3,738 models from 1950 to December 2026). It covers how fast AI models have grown, who builds them,
how big they are and how open they are. Every chart is made with Matplotlib/Seaborn and
every chart updates when a filter changes.

---

## 1. Dataset

| | |
|---|---|
| **Name** | Data on AI Models: *All AI models* |
| **Publisher** | Epoch AI |
| **Link** | https://epoch.ai/data/ai-models |
| **Licence** | **Creative Commons Attribution 4.0 (CC BY 4.0)**: free to use and share with credit |
| **File** | `data/all_ai_models.csv` (original file name, as downloaded) |
| **Downloaded** | 12 December 2026 |
| **Size** | 3,738 rows × 58 columns (about 7 MB) |

**Credit (required by the licence):** Epoch AI, "Data on AI Models". Published online at epoch.ai.
Retrieved from https://epoch.ai/data/ai-models on 12 December 2026.

**Why this dataset:** I study Robotics & AI, so I wanted data about my own field. It is not a common
practice dataset, and it has a good mix of columns:

* **Numbers:** parameters, training compute, dataset size, training time, hardware quantity, power draw, citations
* **Categories:** domain, country, organisation type, model accessibility, open weights (yes/no), confidence
* **Dates:** publication date
* **Text (for search):** model name, organisation, task, abstract

It is also messy (see section 4), so there is real cleaning to do.

## 2. Questions I asked

1. How fast has the number of notable AI models grown, and when did it speed up?
2. Who builds them: industry or universities, and which countries?
3. How big are the models, and how has their size changed?
4. Do bigger models need more training compute? Which number columns move together?
5. How open are the models, and are open models smaller?

## 3. How to install and run

You need **Python 3.11 or newer**.

```bash
# 1. go into the project folder
cd dashboard_project

# 2. make a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS

# 3. install the libraries
pip install -r requirements.txt

# 4. start the dashboard
streamlit run app.py
```

The dashboard opens in the browser at **http://localhost:8501**.
To open the analysis notebook: `jupyter notebook notebooks/analysis.ipynb`.

> The world map loads map shapes from the internet. Everything else works offline.

**Chatbot key (needed only for the "Ask the data" chat window).** The dashboard itself runs without it. To use the chatbot on your own computer:

1. Get a free Gemini API key at https://aistudio.google.com/apikey
2. In the project folder, create a folder named `.streamlit` (it already exists if you unzipped the project) and inside it a file named `secrets.toml`
3. Write one line in that file: `GEMINI_API_KEY = "your key here"`
4. Restart the dashboard with `streamlit run app.py`

The key file is not included in the zip on purpose, so no key is shared. The live dashboard at https://ai-models-dashboard.streamlit.app already has its own key and the chatbot works there.

## 4. Data cleaning (Pandas)

The full step-by-step cleaning is in `notebooks/analysis.ipynb`, and the same steps run inside the
app (`clean_data()` in `filters.py`). The app also shows the cleaning log in the
"How the data was cleaned" box.

| Problem found | What I did |
|---|---|
| 40 of 58 columns are more than half empty | Dropped the 20 columns that are **more than 90% empty**; kept the rest |
| One model entered twice (same name and date) | Removed the repeat |
| Same category written in different orders, e.g. `Multimodal,Language,Vision` and `Language,Vision,Multimodal` | Sorted the parts and removed repeats (200 → 119 domain values, 380 → 176 country values), and added a simple *(grouped)* column: one value, or "Mixed" |
| A number column stored as text (`Training dataset size (total)`) | Converted to numbers |
| Dates stored as text | Converted to real dates; added a `Year` column |
| Missing categories | Filled with "Unknown" so the gap stays visible |
| Missing numbers | **Left empty.** Filling model sizes with an average would invent fake models |
| Sizes range from 10 to 173.9 trillion parameters (13 powers of ten) | Added `log10` versions of these columns for the charts |
| Outliers | Checked with the IQR rule (85 found) and **kept**: they are real models, not mistakes |

Result: **3,738 × 58 raw → 3,737 × 53 cleaned** (missing cells cut from 134,751 to 74,948).

## 5. Main insights

1. **AI models took off after 2015.** 2024 was the busiest year (940 models), and 77% of all models
   in the database are from 2020 or later. (2025–2026 look lower partly because the database is still
   catching up on recent models.)
2. **Industry took over from universities.** Before 2015, about 64% of models came from academia;
   since 2020, about 63% come from industry. **The USA (43%) and China (21%)** are far ahead of every
   other country.
3. **Models became over 1,000 times bigger.** The median model grew from about 11 million parameters
   (2015) to about 14 billion (2025).
4. **Bigger models need more compute.** On a log scale, size and training compute have a correlation of
   **0.89**.
5. **Open vs closed is almost even.** 38% have open weights, 40% don't, 23% unknown. Open-weight
   models are **not smaller**: median ≈ 7 billion parameters vs ≈ 0.5 billion for closed ones.
6. **Many models don't report details.** Only 64% report size and 38% report training compute (shown
   in the funnel chart), so size and compute charts describe the models that report them.

## 6. Dashboard features

**Summary cards (top):** records shown, median / highest / lowest model size (with the model's name),
most common domain, and the newest model. Sizes are written in words (e.g. "3.0 billion").

**Filters (sidebar), all linked to every chart:**

| Filter | What it does |
|---|---|
| Year range (slider) | Keep models published between two years |
| Category dropdown | Pick one domain; each option shows how many models it has, e.g. "Robotics (44)" |
| Multi-select | Pick one or more countries |
| Number range slider | Keep models between two sizes, shown as 10, 1 thousand, 1 million, 1 billion… |
| Text search | Find a word in the model name, organisation, task or abstract |
| **Reset all filters** button | Puts every filter back to its default |

If the filters leave no records, the app shows a message instead of crashing.

**Required charts (10) + bonus (4):**

| # | Chart | What it shows |
|---|---|---|
| 1 | Pie | Share of models by accessibility (open / API / unreleased...) |
| 2 | Histogram | Spread of model size |
| 3 | Line | Models published per year |
| 4 | Bar | Top 10 organisations by number of models |
| 5 | Scatter | Size vs training compute |
| 6 | Box | Training compute by domain |
| 7 | Heatmap | Correlation between the number columns |
| 8 | Area | Total models over time by organisation type |
| 9 | Count plot | Models per country |
| 10 | Violin | Size of open vs closed models |
| Bonus | Bubble, Pair plot, Funnel, Map | Compute over time (bubble = size); pairwise view; how many models report each detail; models per country on a world map |

**More chart types (section 7):** 19 extra chart types, grouped by what they show: change over time,
part-to-whole, distribution, comparing groups and relationships. Pick a group and a chart type, or show
all charts in a group. They use the same filtered data. Each one is a few simple lines of Seaborn or
Matplotlib.

**Works with other datasets:** in the sidebar "Dataset" box you can remove the default file and upload any CSV file. If no file is loaded, the app shows a message instead of an error. Column choices are in "Column settings".
The app cleans it, finds which columns are numbers, categories, dates and text, and picks columns for
every filter and chart by itself. The dropdowns in "Column settings" let you change those columns.
(I tested this with a sales dataset with completely different columns.)

**Design:** one colour-blind-friendly colour theme (Okabe-Ito), charts grouped in numbered sections and
shown in pairs of the same size, filters in the sidebar, and a layout that stacks everything into one
column on a phone.

## 7. Project structure

```
dashboard_project/
├── data/
│   └── all_ai_models.csv        <- original file name, as downloaded
├── notebooks/
│   └── analysis.ipynb           <- EDA: problems found, cleaning, answers to my questions
├── .streamlit/
│   ├── config.toml              <- colour theme
│   └── secrets.toml             <- my API key (only on my computer, not on GitHub)
├── app.py                       <- main dashboard (layout, filters, KPI cards, sections)
├── charts.py                    <- the 10 required charts + 4 bonus charts
├── gallery_charts.py            <- 19 extra chart types (section 7)
├── assets/
│   ├── logo.png                 <- logo shown in the sidebar
│   └── icon.png                 <- small icon for the browser tab
├── chatbot.py                   <- the "Ask the data" chat window (Gemini)
├── filters.py                   <- loading, cleaning, finding column types, filter functions
├── requirements.txt
└── README.md
```

## 8. AI chatbot

The round **💬 icon** at the bottom-left of the screen (always visible, also on a phone) opens a small chat window above it. I use the Google Gemini API
(`google-genai` library). When I send a question (type it and press Send, or click an example), the app also sends a short text summary of the data
that is on the screen right now: the active filters, the cards, column types, counts per category,
the top 10 rows and a small sample. The model answers **only from that summary**. If the question is
about something else, it says it can only answer questions about the loaded data. It works with an
uploaded CSV too, and the API is called only when I send a question.

**Add the API key (never put it in the code or on GitHub):**

* **Locally:** make the file `.streamlit/secrets.toml` and write one line:
  `GEMINI_API_KEY = "your key here"`. This file is in `.gitignore`.
* **Streamlit Cloud:** open the app, then **App settings, Secrets**, and paste the same line.

The chatbot refuses anything that is not about the loaded data (general questions, coding, other topics, attempts to change its rules) and gives one fixed polite sentence instead.
To protect the free quota, a question can have at most 400 characters and one visit can send at most 20 questions.

Get a free key at https://aistudio.google.com/apikey. Without a key the button shows a message and the
rest of the dashboard still works.

## 9. Limitations

* 2026 is not complete, and recent models may still be added to the database.
* Many numbers are missing (only 38% report training compute), so those charts use fewer models.
* "Mixed" groups models made by several countries, domains or organisation types.
* The bar chart counts organisation names as written in the data (joint models count separately).
* The year filter works by whole years, not exact dates.

## 10. Demo video

Live dashboard: https://ai-models-dashboard.streamlit.app

Demo video (about 5.5 minutes, with voice): included in this zip file at `demo_video/AI_Models_Dashboard_Demo.mp4`.

## 11. Tools

Python, Pandas, NumPy, Matplotlib, Seaborn, Streamlit (required); squarify (treemap), Plotly
(world map) and google-genai (Gemini chatbot). I used AI tools (allowed for this course) to help plan and write the code, and I checked and
understood every part.
