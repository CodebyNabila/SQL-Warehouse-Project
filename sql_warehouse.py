import pandas as pd
from sqlalchemy import create_engine, text

# 1. Load the CSV dataset
file_path = "retail_sales_dataset.csv"  # keep your dataset in the same folder
df = pd.read_csv(file_path)

# Convert Date column to proper datetime format
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Show first 5 rows
print("Preview of dataset:")
print(df.head())

# 2. Create SQLite Database (Warehouse)
engine = create_engine("sqlite:///retail_sales_warehouse.db", echo=False)

# 3. Store dataset into SQL warehouse
table_name = "retail_sales"
df.to_sql(table_name, con=engine, if_exists="replace", index=False)

print(f"\nData successfully loaded into table '{table_name}' in warehouse!")

# 4. Run SQL queries for all insights
with engine.connect() as conn:

    # 🔹 1. Top 5 Product Categories by Total Sales
    result = conn.execute(text(f"""
        SELECT "Product Category", SUM("Total Amount") as Total_Sales
        FROM {table_name}
        GROUP BY "Product Category"
        ORDER BY Total_Sales DESC
        LIMIT 5;
    """))
    print("\nTop 5 Product Categories by Sales:")
    for row in result:
        print(row)

    # 🔹 2. Monthly Sales Trend
    result = conn.execute(text(f"""
        SELECT strftime('%Y-%m', Date) as Month, SUM("Total Amount") as Monthly_Sales
        FROM {table_name}
        GROUP BY Month
        ORDER BY Month;
    """))
    print("\nMonthly Sales Trend:")
    for row in result:
        print(row)

    # 🔹 3. Sales by Gender
    result = conn.execute(text(f"""
        SELECT Gender, SUM("Total Amount") as Total_Sales
        FROM {table_name}
        GROUP BY Gender;
    """))
    print("\nSales by Gender:")
    for row in result:
        print(row)

    # 🔹 4. Average Age of Customers by Product Category
    result = conn.execute(text(f"""
        SELECT "Product Category", AVG(Age) as Avg_Age
        FROM {table_name}
        GROUP BY "Product Category"
        ORDER BY Avg_Age DESC;
    """))
    print("\nAverage Age of Customers by Product Category:")
    for row in result:
        print(row)

    # 🔹 5. Top 10 Customers by Total Spending
    result = conn.execute(text(f"""
        SELECT "Customer ID", SUM("Total Amount") as Total_Spending
        FROM {table_name}
        GROUP BY "Customer ID"
        ORDER BY Total_Spending DESC
        LIMIT 10;
    """))
    print("\nTop 10 Customers by Total Spending:")
    for row in result:
        print(row)

    # 🔹 6. Best Selling Products (by Quantity)
    result = conn.execute(text(f"""
        SELECT "Product Category", SUM(Quantity) as Total_Quantity
        FROM {table_name}
        GROUP BY "Product Category"
        ORDER BY Total_Quantity DESC
        LIMIT 5;
    """))
    print("\nBest Selling Products (by Quantity):")
    for row in result:
        print(row)

    # 🔹 7. Average Order Value per Customer
    result = conn.execute(text(f"""
        SELECT "Customer ID", AVG("Total Amount") as Avg_Order_Value
        FROM {table_name}
        GROUP BY "Customer ID"
        ORDER BY Avg_Order_Value DESC
        LIMIT 10;
    """))
    print("\nTop 10 Customers by Avg Order Value:")
    for row in result:
        print(row)

    # 🔹 8. Gender-wise Average Spending
    result = conn.execute(text(f"""
        SELECT Gender, AVG("Total Amount") as Avg_Spending
        FROM {table_name}
        GROUP BY Gender;
    """))
    print("\nGender-wise Average Spending:")
    for row in result:
        print(row)

    # 🔹 9. Age Group-wise Sales
    result = conn.execute(text(f"""
        SELECT 
            CASE 
                WHEN Age < 20 THEN 'Teen (<20)'
                WHEN Age BETWEEN 20 AND 29 THEN 'Young Adult (20-29)'
                WHEN Age BETWEEN 30 AND 39 THEN 'Adult (30-39)'
                WHEN Age BETWEEN 40 AND 49 THEN 'Middle Age (40-49)'
                ELSE 'Senior (50+)' 
            END as Age_Group,
            SUM("Total Amount") as Total_Sales
        FROM {table_name}
        GROUP BY Age_Group
        ORDER BY Total_Sales DESC;
    """))
    print("\nSales by Age Group:")
    for row in result:
        print(row)

    # 🔹 10. Peak Sales Day of Week
    result = conn.execute(text(f"""
        SELECT strftime('%w', Date) as DayOfWeek, SUM("Total Amount") as Total_Sales
        FROM {table_name}
        GROUP BY DayOfWeek
        ORDER BY Total_Sales DESC;
    """))
    print("\nPeak Sales Day of Week (0=Sunday, 6=Saturday):")
    for row in result:
        print(row)
