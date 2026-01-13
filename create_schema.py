import duckdb

DB_PATH = "nexus_retail.duckdb"

con = duckdb.connect(DB_PATH)

# DROP 
con.execute("""
DROP TABLE IF EXISTS FACT_TRANSACTIONS;
DROP TABLE IF EXISTS DIM_PRODUCT;
DROP TABLE IF EXISTS DIM_CUSTOMER;
DROP TABLE IF EXISTS DIM_CHANNEL;
DROP TABLE IF EXISTS DIM_PROMOTION;
DROP TABLE IF EXISTS DIM_DATE;
""")

# DIMENSIONS 

con.execute("""
CREATE TABLE DIM_PRODUCT (
    product_id INTEGER PRIMARY KEY,
    product_name VARCHAR,
    category VARCHAR,
    sub_category VARCHAR,
    brand VARCHAR,
    base_cost DECIMAL(10,2),
    supplier_id INTEGER
);
""")

con.execute("""
CREATE TABLE DIM_CUSTOMER (
    customer_id INTEGER PRIMARY KEY,
    full_name VARCHAR,
    country VARCHAR,
    city VARCHAR,
    region VARCHAR,
    membership_tier VARCHAR,
    join_date DATE,
    last_year_spend DECIMAL(10,2),
    age_group VARCHAR
);
""")

con.execute("""
CREATE TABLE DIM_CHANNEL (
    channel_id INTEGER PRIMARY KEY,
    channel_name VARCHAR,
    commission_rate DECIMAL(4,2)
);
""")

con.execute("""
CREATE TABLE DIM_PROMOTION (
    promo_id INTEGER PRIMARY KEY,
    promo_name VARCHAR,
    discount_type VARCHAR,
    discount_value DECIMAL(10,2),
    is_active BOOLEAN
);
""")

con.execute("""
CREATE TABLE DIM_DATE (
    date_key INTEGER PRIMARY KEY,
    full_date DATE,
    year INTEGER,
    quarter VARCHAR,
    month_name VARCHAR,
    is_weekend BOOLEAN,
    is_holiday BOOLEAN
);
""")

# FACT 

con.execute("""
CREATE TABLE FACT_TRANSACTIONS (
    transaction_id BIGINT PRIMARY KEY,
    customer_id INTEGER,
    product_id INTEGER,
    channel_id INTEGER,
    promo_id INTEGER,
    date_key INTEGER,
    quantity INTEGER,
    sales_amount DECIMAL(10,2),
    discount_amount DECIMAL(10,2),
    tax_amount DECIMAL(10,2),
    shipping_cost DECIMAL(10,2)
);
""")

print("Schema created successfully.")
con.close()
