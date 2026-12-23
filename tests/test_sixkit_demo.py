"""Regression checks for the published, offline Sixkit demo snapshot."""

import json
from pathlib import Path

from experiments.sixkit.designs import collection

DEMO = Path(__file__).parents[1] / "experiments" / "sixkit"


def test_offline_data_matches_layouts():
    bundle = json.loads((DEMO / "sixkit.json").read_bytes())
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    embedded = json.loads(html.split('<script type="application/json" id="data">')[1].split("</script>")[0])
    assert embedded.pop("meshes").keys() == bundle["library"].keys()
    assert embedded == bundle
    assert bundle["models"].keys() == collection().keys()
    for key, (name, layout) in collection().items():
        model = bundle["models"][key]
        structure = model["structure"]
        assert structure["metadata"]["name"] == name
        for block, (kind, x, y, z, axes) in zip(structure["blocks"], layout, strict=True):
            assert block["type_id"] == kind and kind in bundle["library"]
            assert [block[f"origin_{a}"] for a in "xyz"] == [n * bundle["unit"] for n in (x, y, z)]
            assert block["local_x_in_world"] + block["local_y_in_world"] == axes


def test_assembly_steps_join_existing_components():
    bundle = json.loads((DEMO / "sixkit.json").read_bytes())
    for model in bundle["models"].values():
        structure = model["structure"]
        ids = {b["instance_id"] for b in structure["blocks"]}
        assert len(ids) == len(structure["blocks"])
        parts = {frozenset([i]) for i in ids}
        links = [(c["block_a_id"], c["block_b_id"]) for c in structure["connections"]]
        for step in model["plan"]:
            base, moving = frozenset(step["base"]), frozenset(step["moving"])
            parts.remove(base)
            parts.remove(moving)
            assert any((a in base and b in moving) or (b in base and a in moving) for a, b in links)
            parts.add(base | moving)
        assert parts == {frozenset(ids)}
