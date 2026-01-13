import duckdb
import random
import datetime
import numpy as np
from faker import Faker
from decimal import Decimal , ROUND_HALF_UP


DB_PATH = "nexus_retail.duckdb"
FACT_ROWS = 1_000_000
BATCH_SIZE = 50_000
SEED = 42

random.seed(SEED)
np.random.seed(SEED)
faker = Faker()
faker.seed_instance(SEED)

con = duckdb.connect(DB_PATH)

# populate dimensions

def populate_dimensions():

    # dim channel
    con.executemany("""
        INSERT INTO DIM_CHANNEL VALUES (?, ?, ?)
    """, [
        (1, "Mobile App", 0.00),
        (2, "Desktop Web", 0.00),
        (3, "Physical Store", 0.00),
        (4, "Affiliate Link", 0.10)
    ])

    # dim promotions
    promotions = [
        (1, "No Promotion", "None", 0.00, False),
        (2, "Black Friday 24", "Percentage", 0.25, True),
        (3, "Summer Sale", "Percentage", 0.15, True),
        (4, "Welcome Coupon", "Fixed Amount", 20.00, True),
        (5, "Clearance", "Percentage", 0.40, False),
        (6, "Festive Offer", "Percentage", 0.20, True),
        (7, "New User", "Fixed Amount", 15.00, True),
        (8, "Flash Sale", "Percentage", 0.30, True),
        (9, "Bank Offer", "Fixed Amount", 25.00, True),
        (10, "Employee Discount", "Percentage", 0.50, False)
    ]
    con.executemany("INSERT INTO DIM_PROMOTION VALUES (?, ?, ?, ?, ?)", promotions)

    # dim product
    categories = {
        "Electronics": ["Laptops", "Phones"],
        "Clothing": ["T-Shirts", "Jeans", "Hoodies"],
        "Home Decor": ["Furniture", "Lighting"]
    }
    brands = ["TechGiant", "StyleCorp", "HomeComfy"]

    products = []
    for pid in range(100, 150):
        category = random.choice(list(categories))
        sub = random.choice(categories[category])
        products.append((
            pid,
            f"{sub[:-1]} Model {pid}",
            category,
            sub,
            random.choice(brands),
            round(random.uniform(5, 800), 2),
            random.randint(1, 20)
        ))

    con.executemany("INSERT INTO DIM_PRODUCT VALUES (?, ?, ?, ?, ?, ?, ?)", products)

   # dim customer 
    countries = {
        "USA": ("North America", ["New York", "Chicago"]),
        "UK": ("EMEA", ["London", "Manchester"]),
        "Germany": ("EMEA", ["Berlin", "Munich"]),
        "Japan": ("APAC", ["Tokyo", "Osaka"]),
        "India": ("APAC", ["Delhi", "Bangalore"])
    }

    customers = []
    for cid in range(1000, 2000):
        country = random.choice(list(countries))
        region, cities = countries[country]
        spend = round(random.uniform(100, 5000), 2)

        tier = (
            "Bronze" if spend < 500 else
            "Silver" if spend < 2000 else
            "Gold"
        )

        customers.append((
            cid,
            faker.name(),
            country,
            random.choice(cities),
            region,
            tier,
            faker.date_between(
                datetime.date(2020, 1, 1),
                datetime.date(2024, 12, 31)
            ),
            spend,
            random.choice(["18-25", "26-40", "41-60", "60+"])
        ))

    con.executemany("INSERT INTO DIM_CUSTOMER VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", customers)

    # dim date
    start = datetime.date(2023, 1, 1)
    end = datetime.date(2024, 12, 31)

    dates = []
    d = start
    while d <= end:
        dates.append((
            int(d.strftime("%Y%m%d")),
            d,
            d.year,
            f"Q{((d.month - 1)//3)+1}",
            d.strftime("%B"),
            d.weekday() >= 5,
            d.strftime("%m-%d") in ["01-01", "12-25"]
        ))
        d += datetime.timedelta(days=1)

    con.executemany("INSERT INTO DIM_DATE VALUES (?, ?, ?, ?, ?, ?, ?)", dates)

    print("Dimensions populated.")

# fact table
def populate_facts():
    print(" Pre-loading lookup data ")
    
    # 1. Load Product Cost AND Category for Shipping Logic
    # Returns dict: {product_id: (base_cost, category)}
    prod_lookup = dict(con.execute(
        "SELECT product_id, {'cost': base_cost, 'cat': category} FROM DIM_PRODUCT"
    ).fetchall())

    # 2. Load Customer Country AND Tier for Gold Logic
    # Returns dict: {customer_id: (country, tier)}
    cust_lookup = dict(con.execute(
        "SELECT customer_id, {'ctry': country, 'tier': membership_tier} FROM DIM_CUSTOMER"
    ).fetchall())

    # 3. Load Promotions into memory to avoid SQL in loop
    # Returns dict: {promo_id: (type, value)}
    promo_lookup = dict(con.execute(
        "SELECT promo_id, {'type': discount_type, 'val': discount_value} FROM DIM_PROMOTION"
    ).fetchall())

    date_keys = [r[0] for r in con.execute("SELECT date_key FROM DIM_DATE").fetchall()]
    
    print(" Generating 1M rows ")
    
    transaction_id = 1
    # Use a set for faster lookups
    apac_countries = {"India", "Japan"} 

    for _ in range(0, FACT_ROWS, BATCH_SIZE):
        rows = []
        print(f"Generating batch starting at ID {transaction_id}...")
        
        for _ in range(BATCH_SIZE):
            # Select IDs
            cid = random.choice(list(cust_lookup))
            pid = random.choice(list(prod_lookup))
            
            # Lookup Attributes
            cust_data = cust_lookup[cid]
            prod_data = prod_lookup[pid]
            
            channel = random.randint(1, 4)
            # Weighted random for promo (mostly "No Promo" which is usually ID 1)
            # 80% chance of no promo (ID 1), 20% chance of others
            promo = 1 if random.random() < 0.8 else random.randint(2, 10)
            
            date_key = random.choice(date_keys)
            
            # Tier Logic: If Gold, encourage higher quantity/expensive items
            if cust_data['tier'] == 'Gold':
                qty = random.randint(3, 5) # Buy more
            else:
                qty = random.randint(1, 3) # Buy less

            # Price Logic
            # Convert float to Decimal for currency math
            base_cost = Decimal(str(prod_data['cost']))
            price = base_cost * Decimal(str(random.uniform(1.3, 1.8)))
            sales = (price * qty).quantize(Decimal("0.01"))

            # Discount Logic (Lookup from Dict, not SQL)
            discount = Decimal("0.00")
            if promo != 1:
                p_data = promo_lookup[promo]
                d_type = p_data['type']
                d_val = Decimal(str(p_data['val']))

                if d_type == "Percentage":
                    discount = (sales * d_val).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                else:
                    discount = min(d_val, sales)

            # Tax Logic
            tax_rate = Decimal("0.08") if cust_data['ctry'] == "USA" else Decimal("0.20")
            tax = ((sales - discount) * tax_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

            # Shipping Logic (Fixed)
            shipping = Decimal("10.00") # Default
            
            # Category Check for Shipping 
            if prod_data['cat'] == 'Clothing' and cust_data['ctry'] == 'USA':
                shipping = Decimal("5.00")
            elif prod_data['cat'] == 'Home Decor': # Assuming Furniture is in Home Decor
                shipping = Decimal("50.00")
            
            # APAC Multiplier 
            if cust_data['ctry'] in apac_countries:
                shipping *= 3

            rows.append((
                transaction_id, cid, pid, channel, promo,
                date_key, qty, float(sales),
                float(discount), float(tax), float(shipping)
            ))
            transaction_id += 1

        con.executemany("""
            INSERT INTO FACT_TRANSACTIONS
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, rows)

    print("Fact table populated.")


populate_dimensions()
populate_facts()
con.close()
