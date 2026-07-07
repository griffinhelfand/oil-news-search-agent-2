# Oil News Search Agent
A Python-based data collection and analysis project that queries a news API for oil-related headlines, stores the results in structured formats, and applies statistical and machine learning techniques to explore public attention around oil.

## Project Overview
This project answers two connected questions:

1. Does public attention (measured by Google search interest) relate to oil price behavior?
2. What are the dominant topics in oil-related news coverage during the same period?

The pipeline is split across three components:

- A **Search Agent** (`search_agent.py`) that collects oil-related headlines from NewsAPI and stores them in CSV and SQLite formats.
- A **Week 3 statistical analysis** (`week3_analysis.ipynb`) that merges Google Trends data with oil price data to test whether public attention correlates with market behavior.
- A **Week 4 machine learning analysis** (`analysis.ipynb`) that applies TF-IDF vectorization and K-Means clustering to the headline corpus to identify dominant topics.

## Repository Structure

```text
.
├── search_agent.py          # NewsAPI data collection module
├── week3_analysis.ipynb     # Google Trends + oil price correlation analysis
├── analysis.ipynb           # Week 4 ML topic clustering analysis
├── config.yaml              # Non-secret configuration (query, dates, output paths)
├── requirements.txt         # Python dependencies
├── .gitignore               # Excludes secrets, data, and system files
└── README.md                # This file
```

Data files (`head.1.csv`, `oil_data_updated.xlsx`, `news.db`) are excluded from version control and must be generated locally by running the Search Agent.

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/griffinhelfand/oil-news-search-agent-2.git
cd oil-news-search-agent
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up API credentials
Create a `.env` file in the project root with:
```text
NEWS_API_KEY=your_api_key_here
```
A free API key can be obtained at https://newsapi.org/.

## Usage

### Running the Search Agent
The Search Agent queries NewsAPI for oil-related headlines and stores them locally.
```bash
python search_agent.py --query "oil" --days 30
```

Output:
- `head.1.csv` — flat file used by the analysis notebooks
- `news.db` — SQLite database for programmatic access

### Running the Week 3 analysis
Open the Week 3 notebook to examine the relationship between Google search interest and oil prices:
```bash
jupyter notebook week3_analysis.ipynb
```
This notebook merges Google Trends data with oil price data and produces time-series charts, correlation analysis, and an OLS regression.

### Running the Week 4 analysis
Open the Week 4 notebook to run the topic clustering pipeline:
```bash
jupyter notebook analysis.ipynb
```

This notebook builds a TF-IDF representation of the headlines, fits a K-Means model with K=4, labels the resulting clusters, and produces topic visualizations and a similarity matrix.


## Methodology

### Data Collection

Headlines were collected using NewsAPI's `/everything` endpoint, filtered for English-language coverage of oil-related keywords. Article metadata (title, date, source, URL) was stored in both CSV and SQLite formats. Approximately 333 unique headlines were retained after deduplication, spanning 6 unique publication dates.

### Week 3 Statistical Analysis

- **Google Trends** was used as a proxy for public attention around oil, since the collected article dataset did not span enough dates for meaningful time-series analysis.
- Google Trends and daily oil price data were merged on date, producing 28 overlapping observations.
- Analysis included: time-series visualization, scatter plots, Pearson correlation, and OLS regression.
- Result: weak positive correlation (r ≈ 0.30), OLS regression not statistically significant (p = 0.116, R² = 0.09).

### Week 4 Machine Learning

- **TF-IDF vectorization** converted the 333 headlines into numerical features weighted by word importance.
- **K-Means clustering** grouped headlines into topics. K=4 was selected based on silhouette score behavior and cluster interpretability at higher K values.
- **TruncatedSVD** reduced the TF-IDF matrix to two dimensions for scatter plot visualization.
- **Cosine similarity** was computed between cluster centers to evaluate topic distinctness.

The four identified topics were:

1. **Hormuz Shipping & Oil Supply** — focused on physical oil movements and the Strait of Hormuz
2. **Iran, Geopolitics & Diplomacy** — focused on political and diplomatic developments
3. **Energy Reserves, Fuel & Macro Signals** — the dominant cluster, covering broad fuel and macro-market coverage
4. **Consumer / Non-Oil Noise** — off-topic content successfully isolated by the clustering

## Key Findings

- Public search interest for "oil prices" and actual oil prices moved somewhat independently during the collection period, with only a weak positive correlation (r ≈ 0.30).
- News coverage of oil separates cleanly into four interpretable topics, dominated by fuel and macro-market coverage.
- The clustering successfully isolates off-topic articles into a distinct "noise" cluster, demonstrating that unsupervised methods can filter noise from substantive content.
- The Iran and Hormuz clusters share thematic overlap (cosine similarity ≈ 0.30), reflecting that both cover Middle East–related oil events from different angles.
- Cluster quality metrics did not identify a strictly optimal K, so K=4 was chosen based on interpretability and cluster distinctness rather than a purely metric-based optimum.


## Limitations

- The article dataset spans only 6 unique dates due to NewsAPI free-tier retrieval behavior, limiting time-series interpretation.
- The Week 4 topic distribution is uneven, with the Energy Reserves, Fuel & Macro Signals cluster containing approximately 60% of the corpus.
- Cluster quality metrics (silhouette, cosine similarity) did not identify a clearly optimal K, so K=4 was chosen based on interpretability rather than a strict statistical optimum.
- Some vocabulary overlap remains between the Iran and Hormuz clusters because both cover Middle East–related events.
- The Search Agent's collection process is not perfectly filtered, resulting in a small number of non-oil articles that were successfully isolated by the noise cluster.
- Headlines were used instead of full article text, which limits the granularity of the topic separation.


## Author

Griffin Helfand

Intern project completed as part of a four-week assignment focused on data engineering, statistical analysis, and unsupervised machine learning.

