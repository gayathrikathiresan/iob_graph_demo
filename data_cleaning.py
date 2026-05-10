import pandas as pd
import numpy as np

from sklearn.preprocessing import (
    LabelEncoder,
    MinMaxScaler
)

print("Loading datasets...")

# LOAD DATASETS

customers = pd.read_csv(
    "exports/customers.csv"
)

accounts = pd.read_csv(
    "exports/accounts.csv"
)

transactions = pd.read_csv(
    "exports/transactions.csv"
)

print("Datasets loaded successfully")


# =========================================
# CHECK DATASET INFO
# =========================================

print(customers.info())
print(accounts.info())
print(transactions.info())


# =========================================
# CHECK MISSING VALUES
# =========================================

print(customers.isnull().sum())
print(accounts.isnull().sum())
print(transactions.isnull().sum())


# =========================================
# HANDLE MISSING VALUES
# =========================================

customers["email"].fillna(
    "unknown@gmail.com",
    inplace=True
)

customers["phone"].fillna(
    "0000000000",
    inplace=True
)

accounts["risk_score"].fillna(
    0,
    inplace=True
)

accounts["risk_level"].fillna(
    "low",
    inplace=True
)

transactions["description"].fillna(
    "No Description",
    inplace=True
)

transactions["geo_location"].fillna(
    "Unknown",
    inplace=True
)


# =========================================
# REMOVE DUPLICATES
# =========================================

customers.drop_duplicates(inplace=True)

accounts.drop_duplicates(inplace=True)

transactions.drop_duplicates(inplace=True)


# =========================================
# REMOVE INVALID TRANSACTIONS
# =========================================

transactions = transactions[
    transactions["sender_account_id"] !=
    transactions["receiver_account_id"]
]

transactions = transactions[
    transactions["amount"] > 0
]

transactions = transactions[
    transactions["amount"] < 10000000
]


# =========================================
# VALIDATE FOREIGN KEYS
# =========================================

valid_accounts = set(
    accounts["account_id"]
)

transactions = transactions[
    transactions["sender_account_id"].isin(
        valid_accounts
    )
]

transactions = transactions[
    transactions["receiver_account_id"].isin(
        valid_accounts
    )
]


# =========================================
# CONVERT DATATYPES
# =========================================

customers["created_at"] = pd.to_datetime(
    customers["created_at"]
)

accounts["created_at"] = pd.to_datetime(
    accounts["created_at"]
)

transactions["timestamp"] = pd.to_datetime(
    transactions["timestamp"]
)

accounts["risk_score"] = accounts[
    "risk_score"
].astype(float)


# =========================================
# STANDARDIZE TEXT
# =========================================

accounts["status"] = accounts[
    "status"
].str.lower()

accounts["risk_level"] = accounts[
    "risk_level"
].str.lower()

customers["city"] = customers[
    "city"
].str.strip()


# =========================================
# ENCODE CATEGORICAL FEATURES
# =========================================

encoder = LabelEncoder()

transactions["transaction_type"] = (
    encoder.fit_transform(
        transactions["transaction_type"]
    )
)

transactions["channel"] = (
    encoder.fit_transform(
        transactions["channel"]
    )
)

transactions["status"] = (
    encoder.fit_transform(
        transactions["status"]
    )
)


# =========================================
# NORMALIZE NUMERICAL FEATURES
# =========================================

scaler = MinMaxScaler()

transactions["amount"] = scaler.fit_transform(
    transactions[["amount"]]
)

accounts["risk_score"] = scaler.fit_transform(
    accounts[["risk_score"]]
)


# =========================================
# HANDLE OUTLIERS
# =========================================

Q1 = transactions["amount"].quantile(0.25)

Q3 = transactions["amount"].quantile(0.75)

IQR = Q3 - Q1

transactions = transactions[
    ~(
        (
            transactions["amount"]
            < (Q1 - 1.5 * IQR)
        )
        |
        (
            transactions["amount"]
            > (Q3 + 1.5 * IQR)
        )
    )
]


# =========================================
# CREATE NEW FEATURES
# =========================================

txn_count = transactions.groupby(
    "sender_account_id"
).size()

accounts["txn_count"] = accounts[
    "account_id"
].map(txn_count)

avg_amount = transactions.groupby(
    "sender_account_id"
)["amount"].mean()

accounts["avg_amount"] = accounts[
    "account_id"
].map(avg_amount)

accounts.fillna(0, inplace=True)


# =========================================
# SAVE CLEANED DATASETS
# =========================================

customers.to_csv(
    "cleaned/cleaned_customers.csv",
    index=False
)

accounts.to_csv(
    "cleaned/cleaned_accounts.csv",
    index=False
)

transactions.to_csv(
    "cleaned/cleaned_transactions.csv",
    index=False
)

print("Dataset cleaning completed successfully")