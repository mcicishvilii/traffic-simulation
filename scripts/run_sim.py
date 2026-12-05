from pathlib import Path
import pandas as pd
import sumolib
import traci


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    net_path = base_dir / "network" / "junction.net.xml"
    cfg_path = base_dir / "network" / "junction.sumocfg"
    out_csv = base_dir / "outputs" / "step_metrics.csv"

    if net_path.exists():
        net = sumolib.net.readNet(str(net_path))
        edge_ids = [edge.getID() for edge in net.getEdges() if not edge.getID().startswith(":")]
        print(f"Loaded {len(edge_ids)} non-internal edges.")

    traci.start(["sumo", "-c", str(cfg_path), "--no-step-log", "true"])
    rows = []

    try:
        while traci.simulation.getMinExpectedNumber() > 0:
            traci.simulationStep()
            sim_time = traci.simulation.getTime()
            veh_ids = traci.vehicle.getIDList()
            mean_speed = (
                sum(traci.vehicle.getSpeed(v) for v in veh_ids) / len(veh_ids)
                if veh_ids
                else 0.0
            )
            rows.append({
                "time_s": sim_time,
                "active_vehicles": len(veh_ids),
                "mean_speed_mps": round(mean_speed, 3),
                "departed_count": traci.simulation.getDepartedNumber(),
                "arrived_count": traci.simulation.getArrivedNumber(),
            })
    finally:
        traci.close()

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out_csv, index=False)
    print(f"Wrote {len(rows)} steps to {out_csv}")


if __name__ == "__main__":
    main()