import pandas as pd
import networkx as nx

from pyvis.network import Network

print("Loading cleaned datasets...")

# ======================================
# LOAD DATASETS
# ======================================

accounts = pd.read_csv(
    "cleaned/cleaned_accounts.csv"
)

transactions = pd.read_csv(
    "cleaned/cleaned_transactions.csv"
)

print("Datasets loaded successfully")


# ======================================
# CREATE GRAPH
# ======================================

G = nx.DiGraph()


# ======================================
# TAKE SMALL SAMPLE
# ======================================

sample_accounts = accounts.sample(80)

sample_ids = set(
    sample_accounts["account_id"]
)

transactions = transactions[
    transactions["sender_account_id"].isin(
        sample_ids
    )
]

transactions = transactions[
    transactions["receiver_account_id"].isin(
        sample_ids
    )
]


# ======================================
# ADD ACCOUNT NODES
# ======================================

print("Adding account nodes...")

for _, row in sample_accounts.iterrows():

    risk_level = str(
        row["risk_level"]
    ).lower()

    if risk_level == "high":

        color = "red"
        size = 30

    elif risk_level == "medium":

        color = "orange"
        size = 24

    else:

        color = "green"
        size = 18

    G.add_node(

        row["account_id"],

        label=f"ACC{row['account_id']}",

        color=color,

        size=size,

        title=f"""
        Account ID: {row['account_id']}
        <br>
        Risk Level: {row['risk_level']}
        <br>
        Risk Score: {row['risk_score']}
        """
    )


# ======================================
# ADD TRANSACTION EDGES
# ======================================

print("Adding transaction edges...")

for _, row in transactions.iterrows():

    edge_color = "#666"

    edge_width = 1

    # suspicious transaction

    if row["amount"] > 0.8:

        edge_color = "red"
        edge_width = 3

    G.add_edge(

        row["sender_account_id"],

        row["receiver_account_id"],

        color=edge_color,

        width=edge_width,

        title=f"""
        Amount: ₹{row['amount']}
        """,

        arrows="to"
    )


# ======================================
# CREATE INTERACTIVE NETWORK
# ======================================

print("Generating interactive graph...")

net = Network(

    height="950px",

    width="100%",

    bgcolor="#050b18",

    font_color="white",

    directed=True
)


# ======================================
# LOAD GRAPH
# ======================================

net.from_nx(G)


# ======================================
# PHYSICS SETTINGS
# ======================================

net.set_options("""

var options = {

  "nodes": {

    "borderWidth": 2,

    "shadow": true,

    "font": {

      "size": 14,

      "color": "white"

    }

  },

  "edges": {

    "smooth": {

      "type": "dynamic"

    },

    "shadow": true

  },

  "physics": {

    "enabled": true,

    "barnesHut": {

      "gravitationalConstant": -3000,

      "centralGravity": 0.2,

      "springLength": 120,

      "springConstant": 0.04,

      "damping": 0.09

    },

    "minVelocity": 0.75

  },

  "interaction": {

    "hover": true,

    "tooltipDelay": 100,

    "navigationButtons": true

  }

}

""")


# ======================================
# SAVE HTML
# ======================================

net.save_graph(
    "transaction_graph.html"
)

print("Graph visualization created successfully")

print("Open transaction_graph.html in browser")