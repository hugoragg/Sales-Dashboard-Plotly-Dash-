# Sales Dashboard (Plotly Dash)

## Overview

This project consists of an interactive dashboard developed using Plotly Dash to analyze and visualize sales data from a global food company.

The dashboard allows users to explore key business metrics, identify trends, and perform advanced analysis through interactive filters and dynamic visualizations.

---

## Objective

The main objective of this project is to:

* Provide a clear and interactive visualization of sales data
* Enable dynamic analysis through user-selected filters
* Extract insights related to products, stores, and geographical regions
* Support data-driven decision making

---

## Dashboard Features

### Basic Metrics

* Total number of stores
* Total number of products
* Number of states

---

### Sales Analysis

* **Top 10 Products**

  * Displays the best-selling product families using bar charts

* **Monthly Sales**

  * Time series analysis of sales using line charts

* **Sales by State**

  * Comparison of total sales across different regions

---

### Store-Level Analysis

* **Sales by Store**

  * Yearly sales performance for a selected store

* **Promotions Table**

  * Sales distribution by product family
  * Percentage of products under promotion

---

### Advanced Analysis

* **Seasonality Analysis**

  * Daily sales trends
  * Number of products in promotion
  * Highlight of holidays
  * Dual-axis visualization with interactive range slider

* **Comparative Analysis (Bubble Chart)**

  * Comparison across store types or clusters
  * Variables include:

    * Average sales
    * Promotion percentage
    * Number of transactions

* **Heatmap**

  * Visualization of patterns across time
  * Option to compare different years
  * Color scaling to highlight differences

---

## Interactivity

The dashboard is fully interactive and updates dynamically using Dash callbacks:

* Filters include:

  * Store
  * State
  * Year
  * Aggregation type

* Each visualization updates in real time based on user input 

---

## Architecture

The project is structured in a modular way:

* **Data Loading**

  * Multiple datasets are loaded and concatenated

* **Functions**

  * Data processing
  * Metric calculations
  * Graph generation
  * Styling components

* **Components**

  * Layout elements such as headers, tables, dropdowns, and charts

* **Callbacks**

  * Define interactions between user inputs and visual outputs

* **App**

  * Organizes the dashboard structure and launches the server 

---

## Technologies

* Python
* Plotly Dash
* Plotly Graph Objects / Plotly Express
* Pandas

---

## How to Run

1. Install dependencies:

```bash
pip install dash plotly pandas
```

2. Run the application:

```bash
python app.py
```

3. Open in browser:

```bash
http://127.0.0.1:8060/
```

---

## Key Concepts Demonstrated

* Data visualization
* Interactive dashboards
* Data processing with Pandas
* Callback-based interactivity (Dash)
* Business data analysis

---

## Possible Improvements

* Deploy the dashboard online (Render / Heroku)
* Add more advanced filtering options
* Improve UI/UX design
* Integrate real-time data sources

---

## Author

Hugo Raggini Paternain
