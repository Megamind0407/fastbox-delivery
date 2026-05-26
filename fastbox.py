import json
import math
import random
import csv
import sys
import os


#JSON Loading & Normalisation

def load_json(filepath: str) -> dict:
    """Read and parse a JSON file from disk."""
    with open(filepath, "r") as f:
        return json.load(f)


def normalise(data: dict) -> tuple[dict, dict, list]:
    raw_wh = data["warehouses"]
    raw_ag = data["agents"]
    raw_pk = data["packages"]

    # Warehouses
    if isinstance(raw_wh, list):
        warehouses = {w["id"]: w["location"] for w in raw_wh}
    else:
        warehouses = dict(raw_wh)

    # Agents
    if isinstance(raw_ag, list):
        agents = {a["id"]: a["location"] for a in raw_ag}
    else:
        agents = dict(raw_ag)

    # Packages 
    packages = []
    for p in raw_pk:
        packages.append({
            "id":          p["id"],
            "warehouse":   p.get("warehouse") or p.get("warehouse_id"),
            "destination": p["destination"]
        })

    return warehouses, agents, packages



# Distance Helpers

def euclidean(p1: list, p2: list) -> float:
    """Return the Euclidean distance between two 2-D points."""
    return math.sqrt((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2)


# Package → Agent Assignment

def assign_packages(warehouses: dict, agents: dict, packages: list) -> dict:
    assignment = {agent_id: [] for agent_id in agents}

    for pkg in packages:
        warehouse_loc = warehouses[pkg["warehouse"]]

        # Compute distance from every agent to this package's warehouse
        nearest_agent = min(
            agents.keys(),
            key=lambda aid: euclidean(agents[aid], warehouse_loc)
        )

        assignment[nearest_agent].append(pkg)
        print(f"  Package {pkg['id']} (warehouse {pkg['warehouse']}) "
            f"→ assigned to {nearest_agent}")

    return assignment



# Delivery Simulation

def simulate(warehouses: dict, agents: dict,
            assignment: dict, add_delays: bool = False) -> dict:
    
    results = {}

    for agent_id, pkgs in assignment.items():
        total_distance = 0.0
        total_delay    = 0        # bonus -> accumulated delay in minutes
        current_pos    = list(agents[agent_id])   # agent starts at home base

        for pkg in pkgs:
            warehouse_loc = warehouses[pkg["warehouse"]]
            destination   = pkg["destination"]

            # Leg 1: agent travels to warehouse to pick up the package
            leg1 = euclidean(current_pos, warehouse_loc)
            # Leg 2: agent delivers package to destination
            leg2 = euclidean(warehouse_loc, destination)

            total_distance += leg1 + leg2
            current_pos = destination   # agent stays at last delivery point

            # Bonus – random delivery delay
            if add_delays:
                delay = random.randint(1, 10)
                total_delay += delay
                print(f"    [{agent_id}] {pkg['id']}: "
                    f"leg1={leg1:.2f}  leg2={leg2:.2f}  delay={delay} min")
            else:
                print(f"    [{agent_id}] {pkg['id']}: "
                    f"leg1={leg1:.2f}  leg2={leg2:.2f}")

        pkg_count  = len(pkgs)
        efficiency = round(total_distance / pkg_count, 2) if pkg_count > 0 else 0.0

        results[agent_id] = {
            "packages_delivered": pkg_count,
            "total_distance":     round(total_distance, 2),
            "efficiency":         efficiency,
        }
        if add_delays:
            results[agent_id]["total_delay_minutes"] = total_delay

    return results



# Report Generation

def build_report(results: dict) -> dict:
    active = {aid: v for aid, v in results.items() if v["packages_delivered"] > 0}

    if active:
        best = min(active, key=lambda aid: active[aid]["efficiency"])
    else:
        best = None

    report = dict(results)
    report["best_agent"] = best
    return report

# Save the final report to a JSON file
def save_report(report: dict, output_path: str = "report.json") -> None:
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"\n  Report saved → {output_path}")



# Bonus: ASCII Route Visualiser

def ascii_map(warehouses: dict, agents: dict,
            assignment: dict, grid_size: int = 20) -> None:

    # Collect all points to determine scale
    all_x = [loc[0] for loc in list(warehouses.values()) + list(agents.values())]
    all_y = [loc[1] for loc in list(warehouses.values()) + list(agents.values())]
    max_x = max(all_x) or 1
    max_y = max(all_y) or 1

    def scale(point):
        sx = min(int(point[0] / max_x * (grid_size - 1)), grid_size - 1)
        sy = min(int(point[1] / max_y * (grid_size - 1)), grid_size - 1)
        return sx, sy

    # Build blank grid (y-axis flipped so 0,0 is bottom-left)
    grid = [["." for _ in range(grid_size)] for _ in range(grid_size)]

    # Plot warehouses
    for wid, loc in warehouses.items():
        gx, gy = scale(loc)
        grid[grid_size - 1 - gy][gx] = "W"

    # Plot agent starting positions
    for aid, loc in agents.items():
        gx, gy = scale(loc)
        grid[grid_size - 1 - gy][gx] = "A"

    # Plot destinations
    for pkgs in assignment.values():
        for pkg in pkgs:
            gx, gy = scale(pkg["destination"])
            if grid[grid_size - 1 - gy][gx] == ".":
                grid[grid_size - 1 - gy][gx] = "D"

    print("\n  ── ASCII Route Map ──")
    print("  W=Warehouse  A=Agent  D=Destination\n")
    for row in grid:
        print("  " + " ".join(row))
    print()



# Bonus: CSV Export of Top Performer

def export_top_performer_csv(report: dict, output_path: str = "top_performer.csv") -> None:
    best = report.get("best_agent")
    if not best:
        print("  No best agent to export.")
        return

    stats = report[best]
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "agent_id", "packages_delivered", "total_distance", "efficiency"
        ])
        writer.writeheader()
        writer.writerow({
            "agent_id":           best,
            "packages_delivered": stats["packages_delivered"],
            "total_distance":     stats["total_distance"],
            "efficiency":         stats["efficiency"],
        })
    print(f"  Top performer exported → {output_path}")



# Main Runner

def run(input_file: str,
        report_file: str   = "report.json",
        csv_file: str      = "top_performer.csv",
        add_delays: bool   = False,
        show_ascii: bool   = True) -> dict:
    
    print(f"\n{'='*55}")
    print(f"  FastBox Simulation  ←  {os.path.basename(input_file)}")
    print(f"{'='*55}")

    # 1. Load & normalise input
    raw_data = load_json(input_file)
    warehouses, agents, packages = normalise(raw_data)

    print(f"\n  Warehouses : {list(warehouses.keys())}")
    print(f"  Agents     : {list(agents.keys())}")
    print(f"  Packages   : {len(packages)}\n")

    # 2. Assign packages to nearest agents
    print("  [ASSIGNMENT]")
    assignment = assign_packages(warehouses, agents, packages)

    # 3. Simulate deliveries
    print("\n  [SIMULATION]")
    results = simulate(warehouses, agents, assignment, add_delays=add_delays)

    # 4. Build final report
    report = build_report(results)

    # 5. Print summary to console
    print("\n  [REPORT]")
    for agent_id, stats in report.items():
        if agent_id == "best_agent":
            continue
        print(f"    {agent_id}: delivered={stats['packages_delivered']}  "
            f"distance={stats['total_distance']}  "
            f"efficiency={stats['efficiency']}")
    print(f"\n  ★  Best Agent: {report['best_agent']}")

    # 6. Save report.json
    save_report(report, report_file)

    # 7. Bonus – ASCII map
    if show_ascii:
        ascii_map(warehouses, agents, assignment)

    # 8. Bonus – CSV export of top performer
    export_top_performer_csv(report, csv_file)

    return report


if __name__ == "__main__":
    # Accept optional test case filename from data folder
    # Usage : python fastbox.py test1.json
    # Default : inputs/base_case.json
    filename = sys.argv[1] if len(sys.argv) > 1 else "base_case.json"
    input_path = os.path.join("data", filename)

    run(
        input_file  = input_path,
        report_file = "outputs/report.json",
        csv_file    = "outputs/top_performer.csv",
        add_delays  = True,   # Bonus : random delivery delays
        show_ascii  = True,   # Bonus : ASCII route map
    )