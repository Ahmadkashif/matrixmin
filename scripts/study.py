"""Work out every number in the README from the bundled table and save it for the demo page."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "src"))
from matrixmin.study import study  # noqa: E402

out = study()
print(json.dumps({k: v for k, v in out.items() if k not in ("runs", "december_counts", "june_counts")}, indent=1))
