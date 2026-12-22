"""Publish the finished notebook's data without changing the notebook."""

import json
from pathlib import Path

import nbformat
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "JupyterNotebook/raziskovalni_eksperiment.ipynb"
OUTPUT = ROOT / "outputs/tables/experiment_web.json"

EXPORT_CELL = """
experiment_snapshot = {
    "history": {
        "metrics": final_model_comparison.rename(columns={
            "MAE (o. t.)": "state_mae",
            "RMSE (o. t.)": "state_rmse",
            "MAE elektorskih glasov": "electoral_mae",
            "Pravilni zmagovalci": "winners_correct",
        }).rename_axis("model").reset_index().to_dict("records"),
        "cycle_mae": cycle_mae.rename_axis("year").reset_index().to_dict("records"),
        "actual_winners": actual_electoral_winners.to_dict(),
        "winners": {name: winners.to_dict() for name, winners in winner_predictions.items()},
        "grid_size": len(m3_search),
        "perfect_count": len(m3_perfect),
    },
    "forecast": {
        "cutoff": forecast_cutoff_2028.date().isoformat(),
        "election_day": election_day_2028.date().isoformat(),
        "prior_date": prior_date_2028.date().isoformat(),
        "incumbent_party": president_party_2028,
        "incumbent_running": incumbent_running_2028,
        "simulation_count": simulation_count,
        "observation_columns": observation_columns_2028,
        "observations": initial_observations_2028 + new_observations_2028,
        "priors": signal_priors_2028.reset_index(names="signal").to_dict("records"),
        "models": [
            {"name": name, "weights": list(weights),
             "common_sd": float(error_scales_2028[name]["common_sd_pp"]),
             "local_sd": float(error_scales_2028[name]["local_sd_pp"])}
            for name, weights in m3_selected.items()
        ],
        "states": [
            {"code": state, "presidential_lean": float(presidential_lean_2028[state]),
             "midterm_lean": float(midterm_lean_2028[state]), "electors": int(state_electors_2028[state])}
            for state in presidential_lean_2028.index
        ],
        "districts": [
            {"state": district.state, "unit": district.unit, "electors": int(district.electoral_votes),
             "offset": float(district_offsets_2028[district.unit])}
            for district in district_units_2028.itertuples(index=False)
        ],
        "verified_forecast": forecast_2028.to_dict("index"),
    }
}
print(json.dumps(experiment_snapshot, allow_nan=False, ensure_ascii=False))
"""


def main():
    notebook = nbformat.read(NOTEBOOK, as_version=4)
    export = nbformat.v4.new_code_cell(EXPORT_CELL)
    notebook.cells.append(export)
    NotebookClient(
        notebook, timeout=360, resources={"metadata": {"path": str(NOTEBOOK.parent)}},
    ).execute()
    snapshot = json.loads("".join(output.text for output in export.outputs if output.output_type == "stream"))
    OUTPUT.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(OUTPUT, flush=True)


if __name__ == "__main__":
    main()
