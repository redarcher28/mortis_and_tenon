"""榫卯积木的零件库、接口坐标约定、装配体与校验报告契约（v0.1）。

本模块是全项目的唯一数据事实源（Single Source of Truth），负责定义：
- 零件族、接口种类、局部六面 ``(u, v)`` 基向量与 ``BLOCK_LIBRARY``；
- 世界网格边界常量、24 种右手正交旋转校验及局部-世界包围盒换算辅助；
- 顶层装配体 ``SunmaoStructure``、校验报告 ``ValidationReport`` 及 JSON Schema 导出。

校验边界约定：
- Pydantic 层仅强制结构与代数不变量（正尺寸、接口不越界且编号唯一、24 种右手正交旋转、
  ``SunmaoStructure`` 中 ``instance_id`` 与 ``connection_id`` 唯一、``ValidationReport`` 一致性）；
- 几何与语义错误（未知零件类型/实例/接口、自连接、接口复用、越界、碰撞、接口类型或几何不匹配、
  图不连通）留待 ``engine/`` 诊断并写入 ``ValidationReport``，确保非法样例可反序列化进入校验流。
"""

from __future__ import annotations

import os
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, model_validator

# 数据契约版本号，随顶层结构与校验报告一并序列化。
SCHEMA_VERSION = "0.1"

# 榫头和槽口的统一截面宽度，单位为格子。环境变量为空时取默认值。
JOINT_WIDTH = int(os.environ.get("SUNMAO_JOINT_WIDTH") or 1)
# 榫头和槽口的统一截面高度，单位为格子。环境变量为空时取默认值。
JOINT_HEIGHT = int(os.environ.get("SUNMAO_JOINT_HEIGHT") or 1)
# 榫头伸出长度，也是槽口切入深度，单位为格子。环境变量为空时取默认值。
JOINT_DEPTH = int(os.environ.get("SUNMAO_JOINT_DEPTH") or 1)
# 零件主体的默认截面边长，单位为格子。环境变量为空时取默认值。
DEFAULT_SECTION_SIZE = int(os.environ.get("SUNMAO_SECTION_SIZE") or 2)

# 世界体素网格尺寸上限（沿世界 X/Y/Z 轴，单位为格子），默认 20x20x20，可通过环境变量配置。
WORLD_GRID_SIZE_X = int(os.environ.get("SUNMAO_WORLD_SIZE_X") or 20)
WORLD_GRID_SIZE_Y = int(os.environ.get("SUNMAO_WORLD_SIZE_Y") or 20)
WORLD_GRID_SIZE_Z = int(os.environ.get("SUNMAO_WORLD_SIZE_Z") or 20)

Vector3Int = tuple[int, int, int]


def _dot(a: Vector3Int, b: Vector3Int) -> int:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a: Vector3Int, b: Vector3Int) -> Vector3Int:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


class PartFamily(str, Enum):
    """零件族分类，用于按功能归纳零件库并辅助 AI 选件与前端分组。"""

    BEAM = "beam"
    POST = "post"
    PANEL = "panel"
    JOINT_BLOCK = "joint_block"


class Face(str, Enum):
    """零件局部坐标系中的六个面，用来标记接口开在哪一面。"""

    POSITIVE_X = "+X"
    NEGATIVE_X = "-X"
    POSITIVE_Y = "+Y"
    NEGATIVE_Y = "-Y"
    POSITIVE_Z = "+Z"
    NEGATIVE_Z = "-Z"

    def to_normal(self) -> Vector3Int:
        """返回该局部面的单位外法向量。"""
        return _FACE_NORMALS[self]

    def local_basis(self) -> tuple[Vector3Int, Vector3Int]:
        """返回该局部面的 ``(u_axis, v_axis)`` 单位基向量。"""
        return FACE_LOCAL_BASIS[self]


_FACE_NORMALS: dict[Face, Vector3Int] = {
    Face.POSITIVE_X: (1, 0, 0),
    Face.NEGATIVE_X: (-1, 0, 0),
    Face.POSITIVE_Y: (0, 1, 0),
    Face.NEGATIVE_Y: (0, -1, 0),
    Face.POSITIVE_Z: (0, 0, 1),
    Face.NEGATIVE_Z: (0, 0, -1),
}

# 局部六面的 (u, v) 坐标基向量表：
# - +X / -X: u 沿 +Y，v 沿 +Z（面尺寸为 width x height）
# - +Y / -Y: u 沿 +X，v 沿 +Z（面尺寸为 length x height）
# - +Z / -Z: u 沿 +X，v 沿 +Y（面尺寸为 length x width）
FACE_LOCAL_BASIS: dict[Face, tuple[Vector3Int, Vector3Int]] = {
    Face.POSITIVE_X: ((0, 1, 0), (0, 0, 1)),
    Face.NEGATIVE_X: ((0, 1, 0), (0, 0, 1)),
    Face.POSITIVE_Y: ((1, 0, 0), (0, 0, 1)),
    Face.NEGATIVE_Y: ((1, 0, 0), (0, 0, 1)),
    Face.POSITIVE_Z: ((1, 0, 0), (0, 1, 0)),
    Face.NEGATIVE_Z: ((1, 0, 0), (0, 1, 0)),
}


class PortKind(str, Enum):
    """接口种类。榫头为外凸特征，卯口与槽口为内凹特征。"""

    TENON = "tenon"
    MORTISE = "mortise"
    SLOT_CROSS = "slot_cross"
    SLOT_THROUGH = "slot_through"


# v0.1 标准接口互补配对规则（对称关系），供校验引擎消费：
# - 盲榫：tenon <-> mortise
# - 透榫：tenon <-> slot_through
# - 十字半榫：slot_cross <-> slot_cross
COMPATIBLE_PORT_KINDS: dict[PortKind, frozenset[PortKind]] = {
    PortKind.TENON: frozenset({PortKind.MORTISE, PortKind.SLOT_THROUGH}),
    PortKind.MORTISE: frozenset({PortKind.TENON}),
    PortKind.SLOT_CROSS: frozenset({PortKind.SLOT_CROSS}),
    PortKind.SLOT_THROUGH: frozenset({PortKind.TENON}),
}


class WorldAxis(str, Enum):
    """世界坐标系中的六个轴向，用来记录零件摆放后的朝向。"""

    POSITIVE_X = "+X"
    NEGATIVE_X = "-X"
    POSITIVE_Y = "+Y"
    NEGATIVE_Y = "-Y"
    POSITIVE_Z = "+Z"
    NEGATIVE_Z = "-Z"

    def to_vector(self) -> Vector3Int:
        """返回该世界轴向对应的单位整向量。"""
        return _WORLD_AXIS_VECTORS[self]

    def opposite(self) -> WorldAxis:
        """返回相反的世界轴向。"""
        vx, vy, vz = self.to_vector()
        return _VECTOR_TO_WORLD_AXIS[(-vx, -vy, -vz)]

    @classmethod
    def from_vector(cls, vector: Vector3Int) -> WorldAxis:
        """将单位轴向量还原为 ``WorldAxis``，非法向量抛出 ``ValueError``。"""
        return axis_from_vector(vector)


_WORLD_AXIS_VECTORS: dict[WorldAxis, Vector3Int] = {
    WorldAxis.POSITIVE_X: (1, 0, 0),
    WorldAxis.NEGATIVE_X: (-1, 0, 0),
    WorldAxis.POSITIVE_Y: (0, 1, 0),
    WorldAxis.NEGATIVE_Y: (0, -1, 0),
    WorldAxis.POSITIVE_Z: (0, 0, 1),
    WorldAxis.NEGATIVE_Z: (0, 0, -1),
}

_VECTOR_TO_WORLD_AXIS: dict[Vector3Int, WorldAxis] = {vec: axis for axis, vec in _WORLD_AXIS_VECTORS.items()}


def axis_from_vector(vector: Vector3Int) -> WorldAxis:
    """将三维单位轴向量转换为对应的 ``WorldAxis`` 枚举值。"""
    try:
        return _VECTOR_TO_WORLD_AXIS[vector]
    except KeyError as exc:
        raise ValueError(f"Vector {vector!r} is not a unit world axis vector.") from exc


def valid_rotations() -> tuple[tuple[WorldAxis, WorldAxis, WorldAxis], ...]:
    """返回三维空间中全部 24 种合法的右手正交旋转三元组 ``(local_x, local_y, local_z)``。"""
    axes = tuple(WorldAxis)
    rotations: list[tuple[WorldAxis, WorldAxis, WorldAxis]] = []
    for axis_x in axes:
        vx = axis_x.to_vector()
        for axis_y in axes:
            vy = axis_y.to_vector()
            if _dot(vx, vy) == 0:
                axis_z = _VECTOR_TO_WORLD_AXIS[_cross(vx, vy)]
                rotations.append((axis_x, axis_y, axis_z))
    return tuple(rotations)


class Port(BaseModel, frozen=True):
    """零件上的一个接口，记录种类、所在局部面以及面内 ``(u, v)`` 网格偏移。"""

    port_id: str = Field(min_length=1, description="接口在所属零件类型内的唯一编号，例如 tenon_px。")
    kind: PortKind = Field(description="接口种类（tenon / mortise / slot_cross / slot_through）。")
    face: Face = Field(description="接口所在的局部面。插入轴方向沿该面法向。")
    face_offset_u: int = Field(
        ge=0,
        description="接口沿该局部面 u 轴方向的起始格偏移（详见 FACE_LOCAL_BASIS）。",
    )
    face_offset_v: int = Field(
        ge=0,
        description="接口沿该局部面 v 轴方向的起始格偏移（详见 FACE_LOCAL_BASIS）。",
    )


class SunmaoBlockType(BaseModel, frozen=True):
    """零件库中的一种榫卯块，描述所属零件族、主体尺寸以及全部接口分布。"""

    type_id: str = Field(min_length=1, description="零件类型唯一编号，例如 beam_4_both_end_tenon。")
    family: PartFamily = Field(description="零件族分类（beam / post / panel / joint_block）。")
    length: int = Field(gt=0, description="主体沿局部 X 的长度，单位为格子（必须为正整数）。")
    width: int = Field(gt=0, description="主体沿局部 Y 的宽度，单位为格子（必须为正整数）。")
    height: int = Field(gt=0, description="主体沿局部 Z 的高度，单位为格子（必须为正整数）。")
    ports: list[Port] = Field(description="该类型实际拥有的全部接口。数量和分布由这份列表决定。")

    def face_span(self, face: Face) -> tuple[int, int]:
        """返回指定局部面沿 ``(u, v)`` 方向的网格跨度 ``(span_u, span_v)``。"""
        dims = (self.length, self.width, self.height)
        u_vec, v_vec = FACE_LOCAL_BASIS[face]
        span_u = abs(u_vec[0]) * dims[0] + abs(u_vec[1]) * dims[1] + abs(u_vec[2]) * dims[2]
        span_v = abs(v_vec[0]) * dims[0] + abs(v_vec[1]) * dims[1] + abs(v_vec[2]) * dims[2]
        return span_u, span_v

    def face_normal_span(self, face: Face) -> int:
        """返回主体沿指定局部面法向的网格厚度。"""
        dims = (self.length, self.width, self.height)
        normal = face.to_normal()
        return abs(normal[0]) * dims[0] + abs(normal[1]) * dims[1] + abs(normal[2]) * dims[2]

    def get_port(self, port_id: str) -> Port | None:
        """按 ``port_id`` 查找接口，不存在时返回 ``None``。"""
        for port in self.ports:
            if port.port_id == port_id:
                return port
        return None

    def port_local_bounds(self, port: Port) -> tuple[Vector3Int, Vector3Int]:
        """返回接口在零件局部坐标系下的半开整数包围盒 ``(min_corner, max_corner)``。

        - ``PortKind.TENON`` 沿所在面外法向凸出 ``JOINT_DEPTH``；
        - ``MORTISE`` / ``SLOT_CROSS`` / ``SLOT_THROUGH`` 沿所在面内法向凹入 ``JOINT_DEPTH``。
        """
        dims = (self.length, self.width, self.height)
        normal = port.face.to_normal()
        u_vec, _ = FACE_LOCAL_BASIS[port.face]
        outward = 1 if port.kind == PortKind.TENON else -1

        mins = [0, 0, 0]
        maxs = [0, 0, 0]
        for axis in range(3):
            if normal[axis] != 0:
                plane = dims[axis] if normal[axis] > 0 else 0
                other = plane + outward * normal[axis] * JOINT_DEPTH
                mins[axis] = min(plane, other)
                maxs[axis] = max(plane, other)
            elif u_vec[axis] != 0:
                mins[axis] = port.face_offset_u
                maxs[axis] = port.face_offset_u + JOINT_WIDTH
            else:
                mins[axis] = port.face_offset_v
                maxs[axis] = port.face_offset_v + JOINT_HEIGHT
        return (mins[0], mins[1], mins[2]), (maxs[0], maxs[1], maxs[2])

    @model_validator(mode="after")
    def _validate_ports(self) -> SunmaoBlockType:
        seen_ids: set[str] = set()
        for port in self.ports:
            if port.port_id in seen_ids:
                raise ValueError(f"Duplicate port_id '{port.port_id}' in block type '{self.type_id}'.")
            seen_ids.add(port.port_id)

            span_u, span_v = self.face_span(port.face)
            max_u = span_u - JOINT_WIDTH
            max_v = span_v - JOINT_HEIGHT
            if not (0 <= port.face_offset_u <= max_u):
                raise ValueError(
                    f"Port '{port.port_id}' face_offset_u={port.face_offset_u} out of bounds [0, {max_u}] "
                    f"on face {port.face.value} of '{self.type_id}'."
                )
            if not (0 <= port.face_offset_v <= max_v):
                raise ValueError(
                    f"Port '{port.port_id}' face_offset_v={port.face_offset_v} out of bounds [0, {max_v}] "
                    f"on face {port.face.value} of '{self.type_id}'."
                )

            span_n = self.face_normal_span(port.face)
            if port.kind != PortKind.TENON and span_n < JOINT_DEPTH:
                raise ValueError(
                    f"Port '{port.port_id}' ({port.kind.value}) requires depth {JOINT_DEPTH}, "
                    f"exceeding body thickness {span_n} on face {port.face.value} of '{self.type_id}'."
                )
        return self


class SunmaoBlock(BaseModel, frozen=True):
    """一块已经放到世界网格中的榫卯块，包含类型编号和三维刚体位姿。

    ``origin_x`` / ``origin_y`` / ``origin_z`` 语义约定（D-007）：
    表示该零件旋转后**主体包围盒（不含外凸榫头）在世界整数坐标系中的最小角** ``(min_x, min_y, min_z)``。
    即旋转后主体占据半开体素区域 ``[origin_x, origin_x + size_x) x [origin_y, origin_y + size_y)
    x [origin_z, origin_z + size_z)``，可使用 ``world_body_bounds(block_type)`` 直接获取。
    """

    instance_id: str = Field(min_length=1, description="本次摆放的零件实例唯一编号。")
    type_id: str = Field(min_length=1, description="所使用的零件类型编号（对应 BLOCK_LIBRARY 键名）。")
    origin_x: int = Field(description="旋转后主体包围盒（不含外凸榫头）最小角的世界 X 整数坐标。")
    origin_y: int = Field(description="旋转后主体包围盒（不含外凸榫头）最小角的世界 Y 整数坐标。")
    origin_z: int = Field(description="旋转后主体包围盒（不含外凸榫头）最小角的世界 Z 整数坐标。")
    local_x_in_world: WorldAxis = Field(description="局部 +X 轴旋转到世界坐标系后的朝向。")
    local_y_in_world: WorldAxis = Field(description="局部 +Y 轴旋转到世界坐标系后的朝向。")
    local_z_in_world: WorldAxis = Field(description="局部 +Z 轴旋转到世界坐标系后的朝向。")

    @model_validator(mode="after")
    def _validate_right_handed_rotation(self) -> SunmaoBlock:
        vx = self.local_x_in_world.to_vector()
        vy = self.local_y_in_world.to_vector()
        vz = self.local_z_in_world.to_vector()
        if _dot(vx, vy) != 0 or _dot(vx, vz) != 0 or _dot(vy, vz) != 0:
            raise ValueError(
                f"Block '{self.instance_id}' axes "
                f"({self.local_x_in_world.value}, {self.local_y_in_world.value}, {self.local_z_in_world.value}) "
                "must be mutually orthogonal."
            )
        if _cross(vx, vy) != vz:
            raise ValueError(
                f"Block '{self.instance_id}' axes "
                f"({self.local_x_in_world.value}, {self.local_y_in_world.value}, {self.local_z_in_world.value}) "
                "violate the right-hand rule (x cross y must equal z)."
            )
        return self

    def rotation_vectors(self) -> tuple[Vector3Int, Vector3Int, Vector3Int]:
        """返回局部 ``(+X, +Y, +Z)`` 在世界坐标系中的三个正交单位列向量。"""
        return (
            self.local_x_in_world.to_vector(),
            self.local_y_in_world.to_vector(),
            self.local_z_in_world.to_vector(),
        )

    def rotate_vector(self, vector: Vector3Int) -> Vector3Int:
        """将局部三维方向向量旋转到世界坐标系。"""
        rx, ry, rz = self.rotation_vectors()
        return (
            vector[0] * rx[0] + vector[1] * ry[0] + vector[2] * rz[0],
            vector[0] * rx[1] + vector[1] * ry[1] + vector[2] * rz[1],
            vector[0] * rx[2] + vector[1] * ry[2] + vector[2] * rz[2],
        )

    def world_body_bounds(self, block_type: SunmaoBlockType) -> tuple[Vector3Int, Vector3Int]:
        """返回旋转后主体（不含外凸榫头）在世界网格中的半开包围盒 ``(min_corner, max_corner)``。"""
        rx, ry, rz = self.rotation_vectors()
        length, width, height = block_type.length, block_type.width, block_type.height
        size_x = abs(rx[0]) * length + abs(ry[0]) * width + abs(rz[0]) * height
        size_y = abs(rx[1]) * length + abs(ry[1]) * width + abs(rz[1]) * height
        size_z = abs(rx[2]) * length + abs(ry[2]) * width + abs(rz[2]) * height
        return (
            (self.origin_x, self.origin_y, self.origin_z),
            (self.origin_x + size_x, self.origin_y + size_y, self.origin_z + size_z),
        )

    def local_origin_in_world(self, block_type: SunmaoBlockType) -> Vector3Int:
        """返回局部原点 ``(0, 0, 0)`` 变换后的世界整数坐标（用于将局部坐标精确映射到世界网格）。"""
        rx, ry, rz = self.rotation_vectors()
        length, width, height = block_type.length, block_type.width, block_type.height
        return (
            self.origin_x + max(0, -rx[0] * length) + max(0, -ry[0] * width) + max(0, -rz[0] * height),
            self.origin_y + max(0, -rx[1] * length) + max(0, -ry[1] * width) + max(0, -rz[1] * height),
            self.origin_z + max(0, -rx[2] * length) + max(0, -ry[2] * width) + max(0, -rz[2] * height),
        )

    def local_box_to_world(
        self,
        block_type: SunmaoBlockType,
        local_min: Vector3Int,
        local_max: Vector3Int,
    ) -> tuple[Vector3Int, Vector3Int]:
        """将局部半开整数包围盒 ``[local_min, local_max)`` 变换为世界半开包围盒。"""
        base = self.local_origin_in_world(block_type)
        r0 = self.rotate_vector(local_min)
        r1 = self.rotate_vector(local_max)
        p0 = (base[0] + r0[0], base[1] + r0[1], base[2] + r0[2])
        p1 = (base[0] + r1[0], base[1] + r1[1], base[2] + r1[2])
        return (
            (min(p0[0], p1[0]), min(p0[1], p1[1]), min(p0[2], p1[2])),
            (max(p0[0], p1[0]), max(p0[1], p1[1]), max(p0[2], p1[2])),
        )

    def world_port_normal(self, port: Port) -> Vector3Int:
        """返回指定接口在世界坐标系中的单位外法向量。"""
        return self.rotate_vector(port.face.to_normal())

    def world_port_bounds(self, block_type: SunmaoBlockType, port: Port) -> tuple[Vector3Int, Vector3Int]:
        """返回指定接口在世界网格中的半开整数包围盒 ``(min_corner, max_corner)``。"""
        local_min, local_max = block_type.port_local_bounds(port)
        return self.local_box_to_world(block_type, local_min, local_max)


class SunmaoConnection(BaseModel, frozen=True):
    """两块零件之间的一条显式连接，记录配对的零件实例与接口编号。"""

    connection_id: str = Field(min_length=1, description="连接唯一编号。")
    block_a_id: str = Field(min_length=1, description="第一块零件的实例编号。")
    port_a_id: str = Field(min_length=1, description="第一块零件上被使用的接口编号。")
    block_b_id: str = Field(min_length=1, description="第二块零件的实例编号。")
    port_b_id: str = Field(min_length=1, description="第二块零件上被使用的接口编号。")
    joint_kind: str | None = Field(
        default=None,
        description="可选的节点语义标注（例如 mortise_tenon / slot_cross / slot_through）。",
    )


class SunmaoStructure(BaseModel, frozen=True):
    """完整榫卯装配体的顶层结构化契约（D-008 / D-009）。

    Pydantic 层仅校验 ``instance_id`` 与 ``connection_id`` 唯一性及单块位姿代数合法性；
    几何碰撞、越界、未知零件/接口、自连接、接口复用、错配与图连通性由 ``engine/`` 输出 ``ValidationReport``。
    """

    schema_version: str = Field(default=SCHEMA_VERSION, min_length=1, description="装配体契约版本号。")
    blocks: list[SunmaoBlock] = Field(description="装配体包含的全部零件实例列表。")
    connections: list[SunmaoConnection] = Field(default_factory=list, description="显式声明的接口连接列表。")
    metadata: dict[str, str] = Field(default_factory=dict, description="可选元信息（如名称、需求提示词、生成来源）。")

    @model_validator(mode="after")
    def _validate_unique_ids(self) -> SunmaoStructure:
        seen_blocks: set[str] = set()
        for block in self.blocks:
            if block.instance_id in seen_blocks:
                raise ValueError(f"Duplicate block instance_id '{block.instance_id}' in SunmaoStructure.")
            seen_blocks.add(block.instance_id)

        seen_connections: set[str] = set()
        for conn in self.connections:
            if conn.connection_id in seen_connections:
                raise ValueError(f"Duplicate connection_id '{conn.connection_id}' in SunmaoStructure.")
            seen_connections.add(conn.connection_id)
        return self


class ValidationSeverity(str, Enum):
    """校验问题严重级别。"""

    ERROR = "error"
    WARNING = "warning"


class ValidationErrorCode(str, Enum):
    """校验引擎产出的标准错误码，供前端高亮报错零件与 AI 自修复循环消费。"""

    UNKNOWN_BLOCK_TYPE = "unknown_block_type"
    UNKNOWN_BLOCK_INSTANCE = "unknown_block_instance"
    UNKNOWN_PORT = "unknown_port"
    SELF_CONNECTION = "self_connection"
    DUPLICATE_PORT_USE = "duplicate_port_use"
    OUT_OF_BOUNDS = "out_of_bounds"
    COLLISION = "collision"
    PORT_KIND_MISMATCH = "port_kind_mismatch"
    PORT_GEOMETRY_MISMATCH = "port_geometry_mismatch"
    DISCONNECTED_STRUCTURE = "disconnected_structure"


class ValidationIssue(BaseModel, frozen=True):
    """单条几何或连接校验问题，定位到具体零件实例、连接或接口。"""

    code: ValidationErrorCode = Field(description="标准错误码。")
    severity: ValidationSeverity = Field(default=ValidationSeverity.ERROR, description="问题严重级别。")
    message: str = Field(min_length=1, description="面向人类与 AI 自修复的可读错误说明。")
    block_ids: list[str] = Field(default_factory=list, description="关联零件 instance_id 列表，供前端高亮。")
    connection_id: str | None = Field(default=None, description="关联的 connection_id（如适用）。")
    port_ids: list[str] = Field(default_factory=list, description="关联的 port_id 列表（如适用）。")


class ValidationReport(BaseModel, frozen=True):
    """校验引擎对整个 ``SunmaoStructure`` 输出的确定性校验报告（D-009）。"""

    schema_version: str = Field(default=SCHEMA_VERSION, min_length=1, description="契约版本号。")
    is_valid: bool = Field(description="装配体是否通过全部强制校验（存在 error 级别问题时必须为 False）。")
    issues: list[ValidationIssue] = Field(default_factory=list, description="检出的全部问题列表。")
    connected_components: list[list[str]] = Field(
        default_factory=list,
        description="按有效连接划分的连通分量列表，每个分量包含零件 instance_id。",
    )
    summary: str = Field(default="", description="校验摘要，便于日志展示与 AI 自修复提示词注入。")

    @model_validator(mode="after")
    def _validate_consistency(self) -> ValidationReport:
        has_error = any(issue.severity == ValidationSeverity.ERROR for issue in self.issues)
        if self.is_valid and has_error:
            raise ValueError("ValidationReport cannot have is_valid=True when ERROR-severity issues exist.")
        return self


def export_json_schemas() -> dict[str, dict[str, Any]]:
    """导出核心契约模型的 JSON Schema，供前端、后端与 AI 结构化输出消费。"""
    return {
        "SunmaoStructure": SunmaoStructure.model_json_schema(),
        "SunmaoBlockType": SunmaoBlockType.model_json_schema(),
        "ValidationReport": ValidationReport.model_json_schema(),
    }


# v0.1 标准零件库（共 15 种：保留原有 5 种基础件，扩展梁/柱/板/多向节点块与槽口件）。
# 默认截面 2x2，接口截面 1x1，板厚与细槽梁宽为 1，满足椅子、小飞机、中式小亭等结构拼搭。
BLOCK_LIBRARY: dict[str, SunmaoBlockType] = {
    # --- 方梁（BEAM）---
    "beam_4_both_end_tenon": SunmaoBlockType(
        type_id="beam_4_both_end_tenon",
        family=PartFamily.BEAM,
        length=4,
        width=DEFAULT_SECTION_SIZE,
        height=DEFAULT_SECTION_SIZE,
        ports=[
            Port(
                port_id="tenon_nx",
                kind=PortKind.TENON,
                face=Face.NEGATIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="tenon_px",
                kind=PortKind.TENON,
                face=Face.POSITIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
        ],
    ),
    "beam_4_top_mortise": SunmaoBlockType(
        type_id="beam_4_top_mortise",
        family=PartFamily.BEAM,
        length=4,
        width=DEFAULT_SECTION_SIZE,
        height=DEFAULT_SECTION_SIZE,
        ports=[
            Port(
                port_id="mortise_pz",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_Z,
                face_offset_u=1,
                face_offset_v=0,
            ),
        ],
    ),
    "beam_2_side_mortise": SunmaoBlockType(
        type_id="beam_2_side_mortise",
        family=PartFamily.BEAM,
        length=2,
        width=DEFAULT_SECTION_SIZE,
        height=DEFAULT_SECTION_SIZE,
        ports=[
            Port(
                port_id="mortise_py",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_Y,
                face_offset_u=0,
                face_offset_v=0,
            ),
        ],
    ),
    "beam_2_both_end_tenon": SunmaoBlockType(
        type_id="beam_2_both_end_tenon",
        family=PartFamily.BEAM,
        length=2,
        width=DEFAULT_SECTION_SIZE,
        height=DEFAULT_SECTION_SIZE,
        ports=[
            Port(
                port_id="tenon_nx",
                kind=PortKind.TENON,
                face=Face.NEGATIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="tenon_px",
                kind=PortKind.TENON,
                face=Face.POSITIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
        ],
    ),
    "beam_6_slotted": SunmaoBlockType(
        type_id="beam_6_slotted",
        family=PartFamily.BEAM,
        length=6,
        width=1,
        height=DEFAULT_SECTION_SIZE,
        ports=[
            Port(
                port_id="tenon_nx",
                kind=PortKind.TENON,
                face=Face.NEGATIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="tenon_px",
                kind=PortKind.TENON,
                face=Face.POSITIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="slot_cross_pz_1",
                kind=PortKind.SLOT_CROSS,
                face=Face.POSITIVE_Z,
                face_offset_u=1,
                face_offset_v=0,
            ),
            Port(
                port_id="slot_cross_pz_4",
                kind=PortKind.SLOT_CROSS,
                face=Face.POSITIVE_Z,
                face_offset_u=4,
                face_offset_v=0,
            ),
            Port(
                port_id="slot_through_nz_2",
                kind=PortKind.SLOT_THROUGH,
                face=Face.NEGATIVE_Z,
                face_offset_u=2,
                face_offset_v=0,
            ),
        ],
    ),
    # --- 立柱（POST）---
    "post_4_bottom_tenon": SunmaoBlockType(
        type_id="post_4_bottom_tenon",
        family=PartFamily.POST,
        length=DEFAULT_SECTION_SIZE,
        width=DEFAULT_SECTION_SIZE,
        height=4,
        ports=[
            Port(
                port_id="tenon_nz",
                kind=PortKind.TENON,
                face=Face.NEGATIVE_Z,
                face_offset_u=0,
                face_offset_v=0,
            ),
        ],
    ),
    "post_4_both_end_tenon": SunmaoBlockType(
        type_id="post_4_both_end_tenon",
        family=PartFamily.POST,
        length=DEFAULT_SECTION_SIZE,
        width=DEFAULT_SECTION_SIZE,
        height=4,
        ports=[
            Port(
                port_id="tenon_nz",
                kind=PortKind.TENON,
                face=Face.NEGATIVE_Z,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="tenon_pz",
                kind=PortKind.TENON,
                face=Face.POSITIVE_Z,
                face_offset_u=0,
                face_offset_v=0,
            ),
        ],
    ),
    "post_4_slotted": SunmaoBlockType(
        type_id="post_4_slotted",
        family=PartFamily.POST,
        length=DEFAULT_SECTION_SIZE,
        width=DEFAULT_SECTION_SIZE,
        height=4,
        ports=[
            Port(
                port_id="tenon_nz",
                kind=PortKind.TENON,
                face=Face.NEGATIVE_Z,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="tenon_pz",
                kind=PortKind.TENON,
                face=Face.POSITIVE_Z,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_px_mid",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_X,
                face_offset_u=0,
                face_offset_v=2,
            ),
            Port(
                port_id="mortise_py_mid",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_Y,
                face_offset_u=0,
                face_offset_v=2,
            ),
            Port(
                port_id="slot_through_nx_low",
                kind=PortKind.SLOT_THROUGH,
                face=Face.NEGATIVE_X,
                face_offset_u=0,
                face_offset_v=1,
            ),
        ],
    ),
    # --- 板件（PANEL）---
    "panel_4x4_edge_mortise": SunmaoBlockType(
        type_id="panel_4x4_edge_mortise",
        family=PartFamily.PANEL,
        length=4,
        width=4,
        height=1,
        ports=[
            Port(
                port_id="mortise_nx",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_X,
                face_offset_u=1,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_px",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_X,
                face_offset_u=1,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_ny",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_Y,
                face_offset_u=1,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_py",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_Y,
                face_offset_u=1,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_nz_00",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_Z,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_nz_30",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_Z,
                face_offset_u=3,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_nz_03",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_Z,
                face_offset_u=0,
                face_offset_v=3,
            ),
            Port(
                port_id="mortise_nz_33",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_Z,
                face_offset_u=3,
                face_offset_v=3,
            ),
        ],
    ),
    "panel_6x2_slot": SunmaoBlockType(
        type_id="panel_6x2_slot",
        family=PartFamily.PANEL,
        length=6,
        width=2,
        height=1,
        ports=[
            Port(
                port_id="slot_cross_ny",
                kind=PortKind.SLOT_CROSS,
                face=Face.NEGATIVE_Y,
                face_offset_u=2,
                face_offset_v=0,
            ),
            Port(
                port_id="slot_cross_py",
                kind=PortKind.SLOT_CROSS,
                face=Face.POSITIVE_Y,
                face_offset_u=2,
                face_offset_v=0,
            ),
            Port(
                port_id="slot_through_nz",
                kind=PortKind.SLOT_THROUGH,
                face=Face.NEGATIVE_Z,
                face_offset_u=3,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_nx",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_px",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
        ],
    ),
    # --- 节点块（JOINT_BLOCK）---
    "block_2_end_tenon_top_mortise": SunmaoBlockType(
        type_id="block_2_end_tenon_top_mortise",
        family=PartFamily.JOINT_BLOCK,
        length=2,
        width=DEFAULT_SECTION_SIZE,
        height=DEFAULT_SECTION_SIZE,
        ports=[
            Port(
                port_id="tenon_px",
                kind=PortKind.TENON,
                face=Face.POSITIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_pz",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_Z,
                face_offset_u=0,
                face_offset_v=0,
            ),
        ],
    ),
    "joint_block_2way_corner": SunmaoBlockType(
        type_id="joint_block_2way_corner",
        family=PartFamily.JOINT_BLOCK,
        length=DEFAULT_SECTION_SIZE,
        width=DEFAULT_SECTION_SIZE,
        height=DEFAULT_SECTION_SIZE,
        ports=[
            Port(
                port_id="mortise_px",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_py",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_Y,
                face_offset_u=0,
                face_offset_v=0,
            ),
        ],
    ),
    "joint_block_3way_t": SunmaoBlockType(
        type_id="joint_block_3way_t",
        family=PartFamily.JOINT_BLOCK,
        length=DEFAULT_SECTION_SIZE,
        width=DEFAULT_SECTION_SIZE,
        height=DEFAULT_SECTION_SIZE,
        ports=[
            Port(
                port_id="mortise_nx",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_px",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_py",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_Y,
                face_offset_u=0,
                face_offset_v=0,
            ),
        ],
    ),
    "joint_block_3way_corner": SunmaoBlockType(
        type_id="joint_block_3way_corner",
        family=PartFamily.JOINT_BLOCK,
        length=DEFAULT_SECTION_SIZE,
        width=DEFAULT_SECTION_SIZE,
        height=DEFAULT_SECTION_SIZE,
        ports=[
            Port(
                port_id="mortise_px",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_py",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_Y,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_nz",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_Z,
                face_offset_u=0,
                face_offset_v=0,
            ),
        ],
    ),
    "joint_block_4way_cross": SunmaoBlockType(
        type_id="joint_block_4way_cross",
        family=PartFamily.JOINT_BLOCK,
        length=DEFAULT_SECTION_SIZE,
        width=DEFAULT_SECTION_SIZE,
        height=DEFAULT_SECTION_SIZE,
        ports=[
            Port(
                port_id="mortise_nx",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_px",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_X,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_py",
                kind=PortKind.MORTISE,
                face=Face.POSITIVE_Y,
                face_offset_u=0,
                face_offset_v=0,
            ),
            Port(
                port_id="mortise_ny",
                kind=PortKind.MORTISE,
                face=Face.NEGATIVE_Y,
                face_offset_u=0,
                face_offset_v=1,
            ),
        ],
    ),
}
