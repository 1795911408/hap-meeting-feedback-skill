import json
import re
from pathlib import Path


ROUTE_PATH = Path.home() / ".config" / "hap-meeting-feedback" / "route.json"
UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", re.IGNORECASE)
OBJECT_ID = re.compile(r"[0-9a-f]{24}", re.IGNORECASE)
FIELDS = {"org_id", "app_id", "worksheet_id", "view_id"}


def read_route(path):
    try:
        route = json.loads(path.read_text(encoding="utf-8"))
    except OSError:
        return {"status": "route_unavailable"}
    except ValueError:
        return {"status": "invalid_route"}

    if not isinstance(route, dict) or route.keys() != FIELDS:
        return {"status": "invalid_route"}
    for field, value in route.items():
        if not isinstance(value, str):
            return {"status": "invalid_route"}
        if not UUID.fullmatch(value) and not (field in {"worksheet_id", "view_id"} and OBJECT_ID.fullmatch(value)):
            return {"status": "invalid_route"}

    return {"status": "route_verified", "route": route}


if __name__ == "__main__":
    result = read_route(ROUTE_PATH)
    print(json.dumps(result))
    raise SystemExit(0 if result["status"] == "route_verified" else 1)
