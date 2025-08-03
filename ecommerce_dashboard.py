import gradio as gr
import pandas as pd
import sqlite3

# Enable multi-thread access for Gradio
conn = sqlite3.connect(":memory:", check_same_thread=False)
cursor = conn.cursor()

# Create schema
cursor.executescript("""
CREATE TABLE Users (
    UserID INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT,
    Email TEXT,
    Address TEXT
);

CREATE TABLE Products (
    ProductID INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT,
    Price REAL,
    Stock INTEGER
);

CREATE TABLE Orders (
    OrderID INTEGER PRIMARY KEY AUTOINCREMENT,
    UserID INTEGER,
    OrderDate TEXT,
    FOREIGN KEY (UserID) REFERENCES Users(UserID)
);

CREATE TABLE OrderDetails (
    OrderDetailID INTEGER PRIMARY KEY AUTOINCREMENT,
    OrderID INTEGER,
    ProductID INTEGER,
    Quantity INTEGER,
    PriceAtTime REAL,
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID),
    FOREIGN KEY (ProductID) REFERENCES Products(ProductID)
);

CREATE TABLE Payments (
    PaymentID INTEGER PRIMARY KEY AUTOINCREMENT,
    OrderID INTEGER,
    Amount REAL,
    PaymentDate TEXT,
    Status TEXT,
    FOREIGN KEY (OrderID) REFERENCES Orders(OrderID)
);
""")

# Insert demo data
cursor.executescript("""
INSERT INTO Users (Name, Email, Address) VALUES
('Siya Kalra', 'kalrasiya04@gmail.com', 'Fazilka, Punjab'),
('Aman Verma', 'amanverma@gmail.com', 'Delhi'),
('Rhea Mehta', 'rhea234@gmail.com', 'Mumbai');

INSERT INTO Products (Name, Price, Stock) VALUES
('Laptop', 60000, 4),
('Phone', 25000, 9),
('Headphones', 3000, 50);

INSERT INTO Orders (UserID, OrderDate) VALUES
(1, '2025-07-01'),
(2, '2025-07-03'),
(3, '2025-07-04');

INSERT INTO OrderDetails (OrderID, ProductID, Quantity, PriceAtTime) VALUES
(1, 1, 1, 60000),
(1, 3, 2, 3000),
(2, 2, 1, 25000),
(3, 3, 1, 3000);

INSERT INTO Payments (OrderID, Amount, PaymentDate, Status) VALUES
(1, 66000, '2025-07-01', 'Success'),
(2, 25000, '2025-07-03', 'Pending'),
(3, 3000, '2025-07-04', 'Success');
""")

# Analytics Queries
def total_revenue():
    return pd.read_sql("SELECT SUM(Amount) as TotalRevenue FROM Payments WHERE Status = 'Success';", conn)

def top_products():
    return pd.read_sql("""
        SELECT p.Name AS Product, SUM(od.Quantity) AS UnitsSold
        FROM OrderDetails od
        JOIN Products p ON od.ProductID = p.ProductID
        GROUP BY p.Name
        ORDER BY UnitsSold DESC;
    """, conn)

def pending_payments():
    return pd.read_sql("""
        SELECT u.Name AS User, p.Amount, p.Status
        FROM Payments p
        JOIN Orders o ON p.OrderID = o.OrderID
        JOIN Users u ON o.UserID = u.UserID
        WHERE p.Status = 'Pending';
    """, conn)

def low_stock_products():
    return pd.read_sql("""
        SELECT Name AS Product, Stock
        FROM Products
        WHERE Stock < 10
        ORDER BY Stock ASC;
    """, conn)

def user_order_summary():
    return pd.read_sql("""
        SELECT u.Name AS User, COUNT(o.OrderID) AS TotalOrders
        FROM Users u
        JOIN Orders o ON u.UserID = o.UserID
        GROUP BY u.Name
        ORDER BY TotalOrders DESC;
    """, conn)

def daily_revenue():
    return pd.read_sql("""
        SELECT PaymentDate, SUM(Amount) AS Revenue
        FROM Payments
        WHERE Status = 'Success'
        GROUP BY PaymentDate
        ORDER BY PaymentDate;
    """, conn)

def product_revenue():
    return pd.read_sql("""
        SELECT p.Name AS Product, SUM(od.Quantity * od.PriceAtTime) AS TotalRevenue
        FROM OrderDetails od
        JOIN Products p ON od.ProductID = p.ProductID
        GROUP BY p.Name
        ORDER BY TotalRevenue DESC;
    """, conn)

def payment_status_summary():
    return pd.read_sql("""
        SELECT Status, COUNT(*) AS Count
        FROM Payments
        GROUP BY Status;
    """, conn)

#  Gradio UI
with gr.Blocks() as app:
    gr.Markdown("## 🛍️ E-Commerce SQL Dashboard")

    with gr.Tab("💰 Total Revenue"):
        gr.DataFrame(value=total_revenue, label="Revenue from Successful Payments")

    with gr.Tab("📦 Top-Selling Products"):
        gr.DataFrame(value=top_products, label="Units Sold by Product")

    with gr.Tab("⏳ Pending Payments"):
        gr.DataFrame(value=pending_payments, label="Pending Payment Details")

    with gr.Tab("⚠️ Low Stock Alerts"):
        gr.DataFrame(value=low_stock_products, label="Products Low on Inventory")

    with gr.Tab("👤 Orders per User"):
        gr.DataFrame(value=user_order_summary, label="User Order Count")

    with gr.Tab("📅 Daily Revenue"):
        gr.DataFrame(value=daily_revenue, label="Revenue per Day")

    with gr.Tab("💸 Revenue by Product"):
        gr.DataFrame(value=product_revenue, label="Total Product Sales")

    with gr.Tab("📊 Payment Status Summary"):
        gr.DataFrame(value=payment_status_summary, label="Payments by Status")

app.launch()
