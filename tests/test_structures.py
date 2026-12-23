"""Unit and fixture contract tests for ``models.structures`` (v0.1)."""

from __future__ import annotations

import json
from itertools import product
from pathlib import Path

import pytest
from pydantic import ValidationError

import models
import models.structures
from models import (
    BLOCK_LIBRARY,
    COMPATIBLE_PORT_KINDS,
    FACE_LOCAL_BASIS,
    JOINT_DEPTH,
    JOINT_HEIGHT,
    JOINT_WIDTH,
    SCHEMA_VERSION,
    WORLD_GRID_SIZE_X,
    WORLD_GRID_SIZE_Y,
    WORLD_GRID_SIZE_Z,
    Face,
    PartFamily,
    Port,
    PortKind,
    SunmaoBlock,
    SunmaoBlockType,
    SunmaoConnection,
    SunmaoStructure,
    ValidationErrorCode,
    ValidationIssue,
    ValidationReport,
    ValidationSeverity,
    Vector3Int,
    WorldAxis,
    axis_from_vector,
    export_json_schemas,
    valid_rotations,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
VALID_FIXTURES_DIR = REPO_ROOT / "fixtures" / "valid"
INVALID_FIXTURES_DIR = REPO_ROOT / "fixtures" / "invalid"

LEGACY_TYPE_IDS = {
    "beam_4_both_end_tenon",
    "beam_4_top_mortise",
    "beam_2_side_mortise",
    "post_4_bottom_tenon",
    "block_2_end_tenon_top_mortise",
}


def _dot(a: Vector3Int, b: Vector3Int) -> int:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a: Vector3Int, b: Vector3Int) -> Vector3Int:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _box_voxels(bmin: Vector3Int, bmax: Vector3Int) -> set[Vector3Int]:
    return {
        (x, y, z)
        for x in range(bmin[0], bmax[0])
        for y in range(bmin[1], bmax[1])
        for z in range(bmin[2], bmax[2])
    }


def _boxes_overlap(a: tuple[Vector3Int, Vector3Int], b: tuple[Vector3Int, Vector3Int]) -> bool:
    return all(max(a[0][axis], b[0][axis]) < min(a[1][axis], b[1][axis]) for axis in range(3))


def _box_in_world_bounds(box: tuple[Vector3Int, Vector3Int]) -> bool:
    limits = (WORLD_GRID_SIZE_X, WORLD_GRID_SIZE_Y, WORLD_GRID_SIZE_Z)
    return all(0 <= box[0][axis] < box[1][axis] <= limits[axis] for axis in range(3))


def _connected_components(structure: SunmaoStructure) -> list[set[str]]:
    adj: dict[str, set[str]] = {block.instance_id: set() for block in structure.blocks}
    for conn in structure.connections:
        if conn.block_a_id in adj and conn.block_b_id in adj:
            adj[conn.block_a_id].add(conn.block_b_id)
            adj[conn.block_b_id].add(conn.block_a_id)

    visited: set[str] = set()
    components: list[set[str]] = []
    for block in structure.blocks:
        if block.instance_id in visited:
            continue
        comp: set[str] = set()
        stack = [block.instance_id]
        while stack:
            current = stack.pop()
            if current not in comp:
                comp.add(current)
                stack.extend(adj[current] - comp)
        visited |= comp
        components.append(comp)
    return components


def _valid_fixture_paths() -> list[Path]:
    return sorted(VALID_FIXTURES_DIR.glob("*.json"))


def _invalid_fixture_paths() -> list[Path]:
    return sorted(INVALID_FIXTURES_DIR.glob("*.json"))


def test_public_exports_match_structures_module() -> None:
    for symbol in models.__all__:
        assert hasattr(models, symbol)
        assert hasattr(models.structures, symbol)
        assert getattr(models, symbol) is getattr(models.structures, symbol)


def test_world_axis_vector_and_opposite_helpers() -> None:
    vectors = [axis.to_vector() for axis in WorldAxis]
    assert len(vectors) == 6
    assert len(set(vectors)) == 6

    for axis in WorldAxis:
        vec = axis.to_vector()
        assert _dot(vec, vec) == 1
        assert WorldAxis.from_vector(vec) is axis
        assert axis_from_vector(vec) is axis
        opp = axis.opposite()
        assert opp.to_vector() == (-vec[0], -vec[1], -vec[2])
        assert opp.opposite() is axis

    for invalid_vec in [(0, 0, 0), (1, 1, 0), (2, 0, 0), (0, -1, 1)]:
        with pytest.raises(ValueError):
            axis_from_vector(invalid_vec)
        with pytest.raises(ValueError):
            WorldAxis.from_vector(invalid_vec)


def test_all_216_axis_triples_accept_only_24_right_handed_rotations() -> None:
    rotations = valid_rotations()
    assert len(rotations) == 24
    assert len(set(rotations)) == 24
    valid_set = set(rotations)

    accepted = 0
    rejected_non_orthogonal = 0
    rejected_left_handed = 0

    for ax, ay, az in product(WorldAxis, repeat=3):
        vx, vy, vz = ax.to_vector(), ay.to_vector(), az.to_vector()
        is_orthogonal = _dot(vx, vy) == 0 and _dot(vx, vz) == 0 and _dot(vy, vz) == 0
        is_right_handed = is_orthogonal and _cross(vx, vy) == vz

        if is_right_handed:
            assert (ax, ay, az) in valid_set
            block = SunmaoBlock(
                instance_id="b1",
                type_id="beam_4_both_end_tenon",
                origin_x=0,
                origin_y=0,
                origin_z=0,
                local_x_in_world=ax,
                local_y_in_world=ay,
                local_z_in_world=az,
            )
            assert block.rotation_vectors() == (vx, vy, vz)
            accepted += 1
        else:
            assert (ax, ay, az) not in valid_set
            with pytest.raises(ValidationError):
                SunmaoBlock(
                    instance_id="b1",
                    type_id="beam_4_both_end_tenon",
                    origin_x=0,
                    origin_y=0,
                    origin_z=0,
                    local_x_in_world=ax,
                    local_y_in_world=ay,
                    local_z_in_world=az,
                )
            if not is_orthogonal:
                rejected_non_orthogonal += 1
            else:
                rejected_left_handed += 1

    assert accepted == 24
    assert rejected_left_handed == 24
    assert rejected_non_orthogonal == 168


def test_face_local_basis_completeness_orthogonality_and_convention() -> None:
    assert set(FACE_LOCAL_BASIS.keys()) == set(Face)

    expected = {
        Face.POSITIVE_X: ((0, 1, 0), (0, 0, 1)),
        Face.NEGATIVE_X: ((0, 1, 0), (0, 0, 1)),
        Face.POSITIVE_Y: ((1, 0, 0), (0, 0, 1)),
        Face.NEGATIVE_Y: ((1, 0, 0), (0, 0, 1)),
        Face.POSITIVE_Z: ((1, 0, 0), (0, 1, 0)),
        Face.NEGATIVE_Z: ((1, 0, 0), (0, 1, 0)),
    }
    assert FACE_LOCAL_BASIS == expected

    for face in Face:
        u_vec, v_vec = face.local_basis()
        n_vec = face.to_normal()
        assert (u_vec, v_vec) == FACE_LOCAL_BASIS[face]
        assert _dot(u_vec, u_vec) == 1
        assert _dot(v_vec, v_vec) == 1
        assert _dot(n_vec, n_vec) == 1
        assert _dot(u_vec, v_vec) == 0
        assert _dot(u_vec, n_vec) == 0
        assert _dot(v_vec, n_vec) == 0


def test_compatible_port_kinds_are_symmetric_and_complete() -> None:
    assert set(COMPATIBLE_PORT_KINDS.keys()) == set(PortKind)
    for kind_a, partners in COMPATIBLE_PORT_KINDS.items():
        for kind_b in partners:
            assert kind_a in COMPATIBLE_PORT_KINDS[kind_b]


def test_block_library_completeness_bounds_and_disjoint_cavities() -> None:
    assert LEGACY_TYPE_IDS.issubset(BLOCK_LIBRARY.keys())
    families_present = {bt.family for bt in BLOCK_LIBRARY.values()}
    assert families_present == set(PartFamily)

    for key, bt in BLOCK_LIBRARY.items():
        assert bt.type_id == key
        assert bt.length > 0 and bt.width > 0 and bt.height > 0

        # Round-trip re-validation triggers SunmaoBlockType._validate_ports.
        revalidated = SunmaoBlockType.model_validate(bt.model_dump())
        assert revalidated == bt

        port_ids = [port.port_id for port in bt.ports]
        assert len(port_ids) == len(set(port_ids))

        body_box = ((0, 0, 0), (bt.length, bt.width, bt.height))
        cavity_boxes: list[tuple[str, tuple[Vector3Int, Vector3Int]]] = []

        for port in bt.ports:
            assert bt.get_port(port.port_id) == port
            span_u, span_v = bt.face_span(port.face)
            assert 0 <= port.face_offset_u <= span_u - JOINT_WIDTH
            assert 0 <= port.face_offset_v <= span_v - JOINT_HEIGHT

            pmin, pmax = bt.port_local_bounds(port)
            vol = (pmax[0] - pmin[0]) * (pmax[1] - pmin[1]) * (pmax[2] - pmin[2])
            assert vol == JOINT_WIDTH * JOINT_HEIGHT * JOINT_DEPTH

            if port.kind == PortKind.TENON:
                assert not _boxes_overlap((pmin, pmax), body_box)
            else:
                assert bt.face_normal_span(port.face) >= JOINT_DEPTH
                assert all(0 <= pmin[i] < pmax[i] <= body_box[1][i] for i in range(3))
                cavity_boxes.append((port.port_id, (pmin, pmax)))

        assert bt.get_port("__nonexistent__") is None

        for idx, (pid_a, box_a) in enumerate(cavity_boxes):
            for pid_b, box_b in cavity_boxes[idx + 1 :]:
                assert not _boxes_overlap(box_a, box_b), f"Overlapping cavities in {key}: {pid_a} vs {pid_b}"


def test_block_type_rejects_invalid_dimensions_and_ports(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(ValidationError):
        SunmaoBlockType(type_id="zero_len", family=PartFamily.BEAM, length=0, width=2, height=2, ports=[])

    with pytest.raises(ValidationError):
        SunmaoBlockType(
            type_id="dup_ports",
            family=PartFamily.BEAM,
            length=4,
            width=2,
            height=2,
            ports=[
                Port(port_id="p1", kind=PortKind.TENON, face=Face.NEGATIVE_X, face_offset_u=0, face_offset_v=0),
                Port(port_id="p1", kind=PortKind.TENON, face=Face.POSITIVE_X, face_offset_u=0, face_offset_v=0),
            ],
        )

    with pytest.raises(ValidationError):
        SunmaoBlockType(
            type_id="oob_u",
            family=PartFamily.BEAM,
            length=4,
            width=2,
            height=2,
            ports=[
                Port(port_id="bad_u", kind=PortKind.MORTISE, face=Face.POSITIVE_Z, face_offset_u=4, face_offset_v=0),
            ],
        )

    with pytest.raises(ValidationError):
        SunmaoBlockType(
            type_id="oob_v",
            family=PartFamily.PANEL,
            length=4,
            width=4,
            height=1,
            ports=[
                Port(port_id="bad_v", kind=PortKind.MORTISE, face=Face.POSITIVE_X, face_offset_u=0, face_offset_v=1),
            ],
        )

    monkeypatch.setattr(models.structures, "JOINT_DEPTH", 2)
    with pytest.raises(ValidationError):
        SunmaoBlockType(
            type_id="too_thin",
            family=PartFamily.PANEL,
            length=4,
            width=4,
            height=1,
            ports=[
                Port(port_id="deep", kind=PortKind.MORTISE, face=Face.NEGATIVE_Z, face_offset_u=0, face_offset_v=0),
            ],
        )


def test_coordinate_helpers_consistent_across_all_24_rotations() -> None:
    bt = BLOCK_LIBRARY["beam_6_slotted"]  # Asymmetric 6x1x2 with tenon, slot_cross, slot_through
    origin = (5, 7, 3)

    for idx, (ax, ay, az) in enumerate(valid_rotations()):
        block = SunmaoBlock(
            instance_id=f"rot_{idx}",
            type_id=bt.type_id,
            origin_x=origin[0],
            origin_y=origin[1],
            origin_z=origin[2],
            local_x_in_world=ax,
            local_y_in_world=ay,
            local_z_in_world=az,
        )
        bmin, bmax = block.world_body_bounds(bt)
        assert bmin == origin
        assert block.local_box_to_world(bt, (0, 0, 0), (bt.length, bt.width, bt.height)) == (bmin, bmax)

        sx, sy, sz = bmax[0] - bmin[0], bmax[1] - bmin[1], bmax[2] - bmin[2]
        assert sorted((sx, sy, sz)) == sorted((bt.length, bt.width, bt.height))
        assert sx * sy * sz == bt.length * bt.width * bt.height

        for port in bt.ports:
            pmin, pmax = block.world_port_bounds(bt, port)
            normal = block.world_port_normal(port)
            assert _dot(normal, normal) == 1
            p_vol = (pmax[0] - pmin[0]) * (pmax[1] - pmin[1]) * (pmax[2] - pmin[2])
            assert p_vol == JOINT_WIDTH * JOINT_HEIGHT * JOINT_DEPTH

            if port.kind == PortKind.TENON:
                assert not _boxes_overlap((pmin, pmax), (bmin, bmax))
                # Translating the tenon inward by -normal * JOINT_DEPTH lands strictly inside body.
                shifted_min = tuple(pmin[i] - normal[i] * JOINT_DEPTH for i in range(3))
                shifted_max = tuple(pmax[i] - normal[i] * JOINT_DEPTH for i in range(3))
                assert all(bmin[i] <= shifted_min[i] < shifted_max[i] <= bmax[i] for i in range(3))
            else:
                assert all(bmin[i] <= pmin[i] < pmax[i] <= bmax[i] for i in range(3))


@pytest.mark.parametrize(
    ("axes", "expected_body_max", "expected_tenon_px_bounds", "expected_tenon_px_normal"),
    [
        (("+X", "+Y", "+Z"), (6, 4, 4), ((6, 2, 2), (7, 3, 3)), (1, 0, 0)),
        (("+Y", "-X", "+Z"), (4, 6, 4), ((3, 6, 2), (4, 7, 3)), (0, 1, 0)),
        (("-X", "-Y", "+Z"), (6, 4, 4), ((1, 3, 2), (2, 4, 3)), (-1, 0, 0)),
        (("+Z", "+Y", "-X"), (4, 4, 6), ((3, 2, 6), (4, 3, 7)), (0, 0, 1)),
    ],
)
def test_world_body_and_port_bounds_exact_values(
    axes: tuple[str, str, str],
    expected_body_max: Vector3Int,
    expected_tenon_px_bounds: tuple[Vector3Int, Vector3Int],
    expected_tenon_px_normal: Vector3Int,
) -> None:
    bt = BLOCK_LIBRARY["beam_4_both_end_tenon"]
    port = bt.get_port("tenon_px")
    assert port is not None

    block = SunmaoBlock(
        instance_id="beam_test",
        type_id=bt.type_id,
        origin_x=2,
        origin_y=2,
        origin_z=2,
        local_x_in_world=WorldAxis(axes[0]),
        local_y_in_world=WorldAxis(axes[1]),
        local_z_in_world=WorldAxis(axes[2]),
    )
    assert block.world_body_bounds(bt) == ((2, 2, 2), expected_body_max)
    assert block.world_port_bounds(bt, port) == expected_tenon_px_bounds
    assert block.world_port_normal(port) == expected_tenon_px_normal


def test_sunmao_structure_roundtrip_and_id_uniqueness() -> None:
    structure = SunmaoStructure(
        metadata={"name": "pair_demo"},
        blocks=[
            SunmaoBlock(
                instance_id="post_1",
                type_id="post_4_bottom_tenon",
                origin_x=0,
                origin_y=0,
                origin_z=0,
                local_x_in_world=WorldAxis.POSITIVE_Y,
                local_y_in_world=WorldAxis.POSITIVE_X,
                local_z_in_world=WorldAxis.NEGATIVE_Z,
            ),
            SunmaoBlock(
                instance_id="corner_1",
                type_id="joint_block_3way_corner",
                origin_x=0,
                origin_y=0,
                origin_z=4,
                local_x_in_world=WorldAxis.POSITIVE_X,
                local_y_in_world=WorldAxis.POSITIVE_Y,
                local_z_in_world=WorldAxis.POSITIVE_Z,
            ),
        ],
        connections=[
            SunmaoConnection(
                connection_id="c1",
                block_a_id="post_1",
                port_a_id="tenon_nz",
                block_b_id="corner_1",
                port_b_id="mortise_nz",
                joint_kind="mortise_tenon",
            ),
        ],
    )
    assert structure.schema_version == SCHEMA_VERSION
    encoded = structure.model_dump_json()
    decoded = SunmaoStructure.model_validate_json(encoded)
    assert decoded == structure

    # Duplicate block instance_id must be rejected.
    with pytest.raises(ValidationError):
        SunmaoStructure(
            blocks=[structure.blocks[0], structure.blocks[0]],
            connections=[],
        )

    # Duplicate connection_id must be rejected.
    with pytest.raises(ValidationError):
        SunmaoStructure(
            blocks=structure.blocks,
            connections=[structure.connections[0], structure.connections[0]],
        )


def test_sunmao_structure_defers_semantic_errors_to_engine() -> None:
    # Unknown block types, missing instances/ports, self-connections, OOB origins must still parse.
    semantic_invalid = SunmaoStructure(
        blocks=[
            SunmaoBlock(
                instance_id="b1",
                type_id="nonexistent_part_type",
                origin_x=-5,
                origin_y=99,
                origin_z=0,
                local_x_in_world=WorldAxis.POSITIVE_X,
                local_y_in_world=WorldAxis.POSITIVE_Y,
                local_z_in_world=WorldAxis.POSITIVE_Z,
            ),
        ],
        connections=[
            SunmaoConnection(
                connection_id="c_self",
                block_a_id="b1",
                port_a_id="ghost_port",
                block_b_id="b1",
                port_b_id="ghost_port",
            ),
        ],
    )
    assert len(semantic_invalid.blocks) == 1
    assert len(semantic_invalid.connections) == 1


def test_validation_report_roundtrip_and_consistency() -> None:
    warning_report = ValidationReport(
        is_valid=True,
        issues=[
            ValidationIssue(
                code=ValidationErrorCode.PORT_GEOMETRY_MISMATCH,
                severity=ValidationSeverity.WARNING,
                message="Non-fatal advisory warning.",
                block_ids=["b1"],
            ),
        ],
        connected_components=[["b1", "b2"]],
        summary="Valid with 1 warning.",
    )
    assert ValidationReport.model_validate_json(warning_report.model_dump_json()) == warning_report

    error_report = ValidationReport(
        is_valid=False,
        issues=[
            ValidationIssue(
                code=ValidationErrorCode.COLLISION,
                severity=ValidationSeverity.ERROR,
                message="Blocks beam_a and beam_b collide in [4,6)x[2,4)x[2,4).",
                block_ids=["beam_a", "beam_b"],
                connection_id="c_bad_align",
                port_ids=["tenon_px", "mortise_pz"],
            ),
        ],
        connected_components=[["beam_a", "beam_b"]],
        summary="Invalid: 1 collision error.",
    )
    assert error_report.schema_version == SCHEMA_VERSION
    assert ValidationReport.model_validate_json(error_report.model_dump_json()) == error_report

    with pytest.raises(ValidationError):
        ValidationReport(
            is_valid=True,
            issues=[
                ValidationIssue(
                    code=ValidationErrorCode.DISCONNECTED_STRUCTURE,
                    severity=ValidationSeverity.ERROR,
                    message="Two disconnected components detected.",
                    block_ids=["a", "b"],
                ),
            ],
        )


def test_export_json_schemas_roundtrip() -> None:
    schemas = export_json_schemas()
    assert set(schemas.keys()) == {"SunmaoStructure", "SunmaoBlockType", "ValidationReport"}
    assert schemas["SunmaoStructure"] == SunmaoStructure.model_json_schema()
    assert schemas["SunmaoBlockType"] == SunmaoBlockType.model_json_schema()
    assert schemas["ValidationReport"] == ValidationReport.model_json_schema()

    serialized = json.dumps(schemas)
    restored = json.loads(serialized)
    assert restored == schemas
    for schema in restored.values():
        assert schema["type"] == "object"
        assert "properties" in schema


def test_fixture_directories_have_expected_minimum_samples() -> None:
    assert len(_valid_fixture_paths()) >= 2
    assert len(_invalid_fixture_paths()) >= 2


@pytest.mark.parametrize("fixture_path", _valid_fixture_paths(), ids=lambda p: p.name)
def test_valid_fixtures_schema_and_3d_geometry(fixture_path: Path) -> None:
    raw_text = fixture_path.read_text(encoding="utf-8")
    structure = SunmaoStructure.model_validate_json(raw_text)
    assert structure.schema_version == SCHEMA_VERSION
    assert SunmaoStructure.model_validate_json(structure.model_dump_json()) == structure
    assert len(structure.blocks) > 0

    blocks_by_id = {block.instance_id: block for block in structure.blocks}
    body_boxes: dict[str, tuple[Vector3Int, Vector3Int]] = {}
    solid_voxels: dict[str, set[Vector3Int]] = {}

    for block in structure.blocks:
        assert block.type_id in BLOCK_LIBRARY, f"Unknown type_id {block.type_id} in {fixture_path.name}"
        bt = BLOCK_LIBRARY[block.type_id]

        body_box = block.world_body_bounds(bt)
        assert _box_in_world_bounds(body_box), f"{block.instance_id} body out of bounds: {body_box}"
        body_boxes[block.instance_id] = body_box

        voxels = _box_voxels(*body_box)
        for port in bt.ports:
            port_box = block.world_port_bounds(bt, port)
            assert _box_in_world_bounds(port_box), f"{block.instance_id}.{port.port_id} out of bounds: {port_box}"
            port_voxels = _box_voxels(*port_box)
            if port.kind == PortKind.TENON:
                voxels |= port_voxels
            else:
                voxels -= port_voxels
        solid_voxels[block.instance_id] = voxels

    # Pairwise body-box and solid-voxel collision checks.
    block_ids = list(blocks_by_id)
    for idx, id_a in enumerate(block_ids):
        for id_b in block_ids[idx + 1 :]:
            assert not _boxes_overlap(body_boxes[id_a], body_boxes[id_b]), (
                f"Body collision in {fixture_path.name}: {id_a} vs {id_b}"
            )
            assert solid_voxels[id_a].isdisjoint(solid_voxels[id_b]), (
                f"Solid voxel collision in {fixture_path.name}: {id_a} vs {id_b}"
            )

    # Connection compatibility, opposite normals, exact world port bounds, and unique port usage.
    used_ports: set[tuple[str, str]] = set()
    for conn in structure.connections:
        assert conn.block_a_id != conn.block_b_id
        assert conn.block_a_id in blocks_by_id
        assert conn.block_b_id in blocks_by_id

        key_a = (conn.block_a_id, conn.port_a_id)
        key_b = (conn.block_b_id, conn.port_b_id)
        assert key_a not in used_ports, f"Duplicate port use {key_a} in {fixture_path.name}"
        assert key_b not in used_ports, f"Duplicate port use {key_b} in {fixture_path.name}"
        used_ports.add(key_a)
        used_ports.add(key_b)

        block_a, block_b = blocks_by_id[conn.block_a_id], blocks_by_id[conn.block_b_id]
        type_a, type_b = BLOCK_LIBRARY[block_a.type_id], BLOCK_LIBRARY[block_b.type_id]
        port_a, port_b = type_a.get_port(conn.port_a_id), type_b.get_port(conn.port_b_id)
        assert port_a is not None and port_b is not None

        assert port_b.kind in COMPATIBLE_PORT_KINDS[port_a.kind], f"Incompatible ports in {conn.connection_id}"

        normal_a = block_a.world_port_normal(port_a)
        normal_b = block_b.world_port_normal(port_b)
        assert normal_a == (-normal_b[0], -normal_b[1], -normal_b[2]), (
            f"Port normals not opposite in {conn.connection_id}: {normal_a} vs {normal_b}"
        )

        bounds_a = block_a.world_port_bounds(type_a, port_a)
        bounds_b = block_b.world_port_bounds(type_b, port_b)
        assert bounds_a == bounds_b, f"Port bounds mismatch in {conn.connection_id}: {bounds_a} vs {bounds_b}"

    # Single connected component.
    components = _connected_components(structure)
    assert len(components) == 1, f"Fixture {fixture_path.name} has {len(components)} components"


@pytest.mark.parametrize("fixture_path", _invalid_fixture_paths(), ids=lambda p: p.name)
def test_invalid_fixtures_behave_as_documented(fixture_path: Path) -> None:
    raw_text = fixture_path.read_text(encoding="utf-8")
    payload = json.loads(raw_text)
    expected_stage = payload["metadata"]["expected_stage"]
    assert expected_stage in {"pydantic", "engine"}

    if expected_stage == "pydantic":
        with pytest.raises(ValidationError):
            SunmaoStructure.model_validate_json(raw_text)
        return

    # Engine-stage invalid fixtures MUST parse as SunmaoStructure and fail geometric/graph invariants.
    structure = SunmaoStructure.model_validate_json(raw_text)
    expected_errors = set(structure.metadata["expected_errors"].split(","))

    blocks_by_id = {block.instance_id: block for block in structure.blocks}
    body_boxes = {b.instance_id: b.world_body_bounds(BLOCK_LIBRARY[b.type_id]) for b in structure.blocks}

    detected_errors: set[str] = set()
    block_ids = list(blocks_by_id)
    for idx, id_a in enumerate(block_ids):
        for id_b in block_ids[idx + 1 :]:
            if _boxes_overlap(body_boxes[id_a], body_boxes[id_b]):
                detected_errors.add(ValidationErrorCode.COLLISION.value)

    for conn in structure.connections:
        block_a, block_b = blocks_by_id[conn.block_a_id], blocks_by_id[conn.block_b_id]
        type_a, type_b = BLOCK_LIBRARY[block_a.type_id], BLOCK_LIBRARY[block_b.type_id]
        port_a, port_b = type_a.get_port(conn.port_a_id), type_b.get_port(conn.port_b_id)
        assert port_a is not None and port_b is not None
        normal_a = block_a.world_port_normal(port_a)
        normal_b = block_b.world_port_normal(port_b)
        bounds_a = block_a.world_port_bounds(type_a, port_a)
        bounds_b = block_b.world_port_bounds(type_b, port_b)
        if normal_a != (-normal_b[0], -normal_b[1], -normal_b[2]) or bounds_a != bounds_b:
            detected_errors.add(ValidationErrorCode.PORT_GEOMETRY_MISMATCH.value)

    if len(_connected_components(structure)) > 1:
        detected_errors.add(ValidationErrorCode.DISCONNECTED_STRUCTURE.value)

    assert expected_errors.issubset(detected_errors), (
        f"{fixture_path.name}: expected {expected_errors}, detected {detected_errors}"
    )
