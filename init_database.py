"""
Initialize database with schema and sample data.
"""
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from database import engine, SessionLocal, init_db
from models import Transaction, Merchant, ChatLog


def create_sample_merchants(db: Session):
    """Create sample merchants."""
    merchants_data = [
        {"merchant_id": "MERCH001", "merchant_name": "S1lk Pay", "country": "Kazakhstan", "category": "Payment"},
        {"merchant_id": "MERCH002", "merchant_name": "Kazakh Bank", "country": "Kazakhstan", "category": "Banking"},
        {"merchant_id": "MERCH003", "merchant_name": "Almaty Mall", "country": "Kazakhstan", "category": "Retail"},
        {"merchant_id": "MERCH004", "merchant_name": "Astana Store", "country": "Kazakhstan", "category": "Retail"},
        {"merchant_id": "MERCH005", "merchant_name": "TechShop KZ", "country": "Kazakhstan", "category": "Electronics"},
        {"merchant_id": "MERCH006", "merchant_name": "Moscow Market", "country": "Russia", "category": "Retail"},
        {"merchant_id": "MERCH007", "merchant_name": "SPB Bank", "country": "Russia", "category": "Banking"},
        {"merchant_id": "MERCH008", "merchant_name": "US Retailer", "country": "USA", "category": "Retail"},
        {"merchant_id": "MERCH009", "merchant_name": "NYC Store", "country": "USA", "category": "Retail"},
        {"merchant_id": "MERCH010", "merchant_name": "London Shop", "country": "UK", "category": "Retail"},
    ]
    
    for merch_data in merchants_data:
        existing = db.query(Merchant).filter(Merchant.merchant_id == merch_data["merchant_id"]).first()
        if not existing:
            merchant = Merchant(**merch_data)
            db.add(merchant)
    
    db.commit()
    print(f"Created {len(merchants_data)} merchants")


def create_sample_transactions(db: Session, count: int = 1000):
    """Create sample transactions."""
    merchants = db.query(Merchant).all()
    if not merchants:
        print("No merchants found. Creating merchants first...")
        create_sample_merchants(db)
        merchants = db.query(Merchant).all()
    
    statuses = ["approved", "declined"]
    countries = ["Kazakhstan", "Russia", "USA", "UK"]
    
    # Date ranges
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 12, 31)
    
    transactions = []
    
    for i in range(count):
        merchant = random.choice(merchants)
        days_offset = random.randint(0, (end_date - start_date).days)
        transaction_date = start_date + timedelta(days=days_offset)
        
        # Q1 2024 focus for S1lk Pay
        if merchant.merchant_name == "S1lk Pay" and random.random() > 0.7:
            q1_start = datetime(2024, 1, 1)
            q1_end = datetime(2024, 3, 31)
            days_offset = random.randint(0, (q1_end - q1_start).days)
            transaction_date = q1_start + timedelta(days=days_offset)
        
        # October focus
        if random.random() > 0.9:
            transaction_date = datetime(2024, 10, random.randint(1, 31))
        
        status = random.choice(statuses)
        # Approve 85% of transactions
        if random.random() < 0.85:
            status = "approved"
        else:
            status = "declined"
        
        amount = round(random.uniform(10.0, 5000.0), 2)
        cid = f"CID{random.randint(10000, 99999)}"
        
        transaction = Transaction(
            transaction_id=f"TXN{str(i).zfill(6)}",
            merchant_id=merchant.merchant_id,
            merchant_name=merchant.merchant_name,
            cid=cid,
            amount=amount,
            currency="USD",
            country=merchant.country,
            status=status,
            transaction_date=transaction_date
        )
        transactions.append(transaction)
    
    db.bulk_save_objects(transactions)
    db.commit()
    print(f"Created {count} transactions")


def main():
    """Main initialization function."""
    print("Initializing database...")
    
    # Create tables
    init_db()
    print("Database tables created")
    
    # Create session
    db = SessionLocal()
    
    try:
        # Create sample data
        print("Creating sample merchants...")
        create_sample_merchants(db)
        
        print("Creating sample transactions...")
        create_sample_transactions(db, count=2000)
        
        print("Database initialization complete!")
        
        # Print statistics
        merchant_count = db.query(Merchant).count()
        transaction_count = db.query(Transaction).count()
        print(f"\nStatistics:")
        print(f"  Merchants: {merchant_count}")
        print(f"  Transactions: {transaction_count}")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    main()

