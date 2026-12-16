# 📊 Sales Data Analysis Using Python

Analysis of a year of e-commerce sales (12 monthly CSV files, 13,000+ orders) to find sales trends, top products and city-level insights.

**Tools:** Python · Pandas · NumPy · Matplotlib · Google Colab

## What I did
- Combined 12 monthly CSV files into one dataset
- Cleaned the data: removed empty rows, repeated header rows and duplicates; fixed data types
- Engineered new columns: month, hour, city, total sales
- Analyzed monthly sales, top-selling products and sales by city
- Visualized everything with Matplotlib

## Key findings
- Total revenue: ₹35.6M from 13,370 orders
- **December** is the best month; Oct–Dec brings ~38% of yearly revenue
- **Chennai** is the top city by revenue
- **USB-C Cable** sells the most units, but **Wireless Earbuds** earn the most revenue
- Orders peak between **6–9 PM**

## How to run
Open `sales_analysis.ipynb` in [Google Colab](https://colab.research.google.com) (File → Upload notebook) and click **Runtime → Run all**. The dataset is generated inside the notebook, so nothing else is needed.

*The data is synthetic, created inside the notebook.*
