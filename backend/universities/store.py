from typing import Any

all_programs_arg_store: dict[str, Any] = {
    "entry_budget_score_min": None,
    "entry_budget_score_max": None,
    "entry_paid_score_min": None,
    "entry_paid_score_max": None,
    "union": None,
    "only_budget": None
}

all_vuzes_arg_store: dict[str, Any] = {
    "only_budget": None,
    "vuz_is_governmental": None,
    "has_dormitory": None
}

def store_args(store: dict[str, Any], args: dict[str, Any]):
    for key in store.keys():
        val = args.get(key, None)
        store[key] = val


