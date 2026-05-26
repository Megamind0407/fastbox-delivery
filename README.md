# FastBox Delivery System Simulator

A Python-based logistics and delivery simulation system that models one day of operations for a delivery company.

The simulator:
- Reads warehouse, agent, and package data from JSON files
- Assigns packages to the nearest delivery agents
- Simulates package pickup and delivery routes
- Calculates total travel distance and efficiency scores
- Identifies the best-performing delivery agent
- Generates JSON reports and CSV exports
- Displays an ASCII route map for visualization

---

# Features

## Core Features
- JSON input support
- Package-to-agent assignment
- Euclidean distance calculation
- Delivery route simulation
- Agent performance analysis
- JSON report generation

## Bonus Features
- Random delivery delays
- ASCII route visualization
- CSV export of top-performing agent
- Multiple JSON format support

---

# Project Structure

```plaintext
FastBox/
│
├── fastbox.py
│
├── data/
│   ├── base_case.json
│   ├── test1.json
│   └── test2.json
│
├── outputs/
│   ├── report.json
│   └── top_performer.csv
│
└── README.md
```

# Supported Input Formats
## Format A

```
{
  "warehouses": [
    { "id": "W1", "location": [0, 0] }
  ],
  "agents": [
    { "id": "A1", "location": [1, 1] }
  ],
  "packages": [
    {
      "id": "P1",
      "warehouse": "W1",
      "destination": [5, 5]
    }
  ]
}
```

## Format B

```
{
  "warehouses": {
    "W1": [0, 0]
  },
  "agents": {
    "A1": [1, 1]
  },
  "packages": [
    {
      "id": "P1",
      "warehouse_id": "W1",
      "destination": [5, 5]
    }
  ]
}
```

# How It Works

## Step 1 — Load JSON Data
The simulator loads warehouse, agent, and package data from the input JSON file.

## Step 2 — Normalise Data
Both supported JSON formats are converted into a common internal structure.

## Step 3 — Assign Packages
Each package is assigned to the nearest delivery agent based on Euclidean distance to the warehouse.

## Step 4 — Simulate Deliveries

For every package:

1. Agent travels to warehouse
2. Package is picked up
3. Package is delivered to destination
Total travel distance is calculated.

## Step 5 — Generate Report

The simulator calculates:

Packages delivered
Total distance traveled
Efficiency score
Best-performing agent

## Step 6 — Export Outputs

Generated outputs:

report.json
top_performer.csv
ASCII route map

# Running the Project
## Default Run
```
python fastbox.py
```

```
data/base_case.json
```
## Run Custom Test Case
```
python fastbox.py test1.json
```

```
data/test1.json
```

# Output Files

## report.json

Contains:
Agent statistics
Total distance
Efficiency scores
Best agent

## Example
```
{
  "A1": {
    "packages_delivered": 2,
    "total_distance": 15.2,
    "efficiency": 7.6
  },
  "best_agent": "A1"
}
```

## top_performer.csv
Exports the best-performing delivery agent.

## Example
```
agent_id,packages_delivered,total_distance,efficiency
A1,2,15.2,7.6
```

## Efficiency Formula
```
Efficiency = Total Distance / Packages Delivered
```
Lower efficiency score means better performance.

## ASCII Route Map
```
W = Warehouse
A = Agent
D = Delivery Destination
```

## Example
```
. . . W . . .
. . A . . D .
. . . . . . .

```
# Example Console Output
```
=======================================================
  FastBox Simulation  ←  base_case.json
=======================================================

  Warehouses : ['W1']
  Agents     : ['A1', 'A2']
  Packages   : 3

  [ASSIGNMENT]
  Package P1 → assigned to A1

  [SIMULATION]
  [A1] P1: leg1=2.00 leg2=5.00 delay=4 min

  [REPORT]
  A1: delivered=2 distance=15.2 efficiency=7.6

  ★ Best Agent: A1

  ```
  
