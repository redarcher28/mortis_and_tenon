"""面向 mesh 转换的榫卯块数据。

mesh2brick 的做法是：先把 mesh 体素化，再用能铺满占用格子的矩形砖覆盖每一层。
本模块按同一粒度定义榫卯块：零件类型只描述体素尺寸；榫头和槽口放到具体摆放实例上，
等相邻块确定后再按接触面生成。这样可以直接复用“体素覆盖”这一步，而不必先准备大量固定接口的零件。
"""

import os
from enum import Enum

from pydantic import BaseModel, Field


# 榫头和槽口的统一截面宽度，单位为体素。环境变量为空时取默认值。
JOINT_WIDTH = int(os.environ.get("SUNMAO_JOINT_WIDTH") or 1)
# 榫头和槽口的统一截面高度，单位为体素。环境变量为空时取默认值。
JOINT_HEIGHT = int(os.environ.get("SUNMAO_JOINT_HEIGHT") or 1)
# 榫头伸出长度，也是槽口切入深度，单位为体素。环境变量为空时取默认值。
JOINT_DEPTH = int(os.environ.get("SUNMAO_JOINT_DEPTH") or 1)
# 与 mesh2brick 一样，默认每块零件先只占一层体素。环境变量为空时取默认值。
DEFAULT_BLOCK_HEIGHT = int(os.environ.get("SUNMAO_BLOCK_HEIGHT") or 1)


class Face(Enum):
    """零件局部坐标系中的六个面，用来标记接口开在哪一面。"""

    POSITIVE_X = "+X"
    NEGATIVE_X = "-X"
    POSITIVE_Y = "+Y"
    NEGATIVE_Y = "-Y"
    POSITIVE_Z = "+Z"
    NEGATIVE_Z = "-Z"


class PortKind(Enum):
    """接口种类。榫头是凸出部分，槽口是凹入部分。"""

    TENON = "tenon"
    MORTISE = "mortise"


class WorldAxis(Enum):
    """世界坐标系中的六个轴向，用来记录零件摆放后的朝向。"""

    POSITIVE_X = "+X"
    NEGATIVE_X = "-X"
    POSITIVE_Y = "+Y"
    NEGATIVE_Y = "-Y"
    POSITIVE_Z = "+Z"
    NEGATIVE_Z = "-Z"


class Port(BaseModel, frozen=True):
    """一块已摆放零件上的一个接口。接口属于实例，因为要等相邻块确定后才能决定开榫还是开槽。"""

    # 接口在所属零件实例内的编号，例如 tenon_pz_0。
    port_id: str = Field(description="接口在所属零件实例内的编号，例如 tenon_pz_0。")
    # 接口种类，只能是榫头或槽口。
    kind: PortKind = Field(description="接口种类，只能是榫头或槽口。")
    # 接口所在的局部面。插入方向沿该面的外法向。
    face: Face = Field(description="接口所在的局部面。插入方向沿该面的外法向。")
    # 接口在该面上的第一个体素坐标。
    face_offset_u: int = Field(description="接口在该面上的第一个体素坐标。")
    # 接口在该面上的第二个体素坐标。
    face_offset_v: int = Field(description="接口在该面上的第二个体素坐标。")


class SunmaoBlockType(BaseModel, frozen=True):
    """零件库中的一种榫卯块。类型只记录体素尺寸，不预置接口。"""

    # 零件类型编号，例如 block_2x4x1。
    type_id: str = Field(description="零件类型编号，例如 block_2x4x1。")
    # 主体沿局部 X 覆盖的体素数。
    length: int = Field(description="主体沿局部 X 覆盖的体素数。")
    # 主体沿局部 Y 覆盖的体素数。
    width: int = Field(description="主体沿局部 Y 覆盖的体素数。")
    # 主体沿局部 Z 覆盖的体素数。默认与 mesh2brick 一样为 1。
    height: int = Field(description="主体沿局部 Z 覆盖的体素数。默认与 mesh2brick 一样为 1。")


class SunmaoBlock(BaseModel, frozen=True):
    """一块已经放到世界体素网格中的榫卯块，包含类型、位姿和按接触面生成的接口。"""

    # 这一次摆放的实例编号。
    instance_id: str = Field(description="这一次摆放的实例编号。")
    # 所使用的零件类型编号，必须能在零件库中找到。
    type_id: str = Field(description="所使用的零件类型编号，必须能在零件库中找到。")
    # 主体包围盒最小角的世界 X 坐标。
    origin_x: int = Field(description="主体包围盒最小角的世界 X 坐标。")
    # 主体包围盒最小角的世界 Y 坐标。
    origin_y: int = Field(description="主体包围盒最小角的世界 Y 坐标。")
    # 主体包围盒最小角的世界 Z 坐标。
    origin_z: int = Field(description="主体包围盒最小角的世界 Z 坐标。")
    # 局部 +X 轴摆到世界中的方向。
    local_x_in_world: WorldAxis = Field(description="局部 +X 轴摆到世界中的方向。")
    # 局部 +Y 轴摆到世界中的方向。
    local_y_in_world: WorldAxis = Field(description="局部 +Y 轴摆到世界中的方向。")
    # 局部 +Z 轴摆到世界中的方向。
    local_z_in_world: WorldAxis = Field(description="局部 +Z 轴摆到世界中的方向。")
    # 该实例实际启用的接口。未与其他块接触的面保持空置。
    ports: list[Port] = Field(description="该实例实际启用的接口。未与其他块接触的面保持空置。")


class SunmaoConnection(BaseModel, frozen=True):
    """两块零件之间的一条连接，记录哪两个接口配成一对。"""

    # 连接编号。
    connection_id: str = Field(description="连接编号。")
    # 第一块零件的实例编号。
    block_a_id: str = Field(description="第一块零件的实例编号。")
    # 第一块零件上被使用的接口编号。
    port_a_id: str = Field(description="第一块零件上被使用的接口编号。")
    # 第二块零件的实例编号。
    block_b_id: str = Field(description="第二块零件的实例编号。")
    # 第二块零件上被使用的接口编号。
    port_b_id: str = Field(description="第二块零件上被使用的接口编号。")


class SunmaoStructure(BaseModel, frozen=True):
    """一座由榫卯块拼成的完整结构，对应数据集中的一条样本。"""

    # 这一条结构样本的编号。
    structure_id: str = Field(description="这一条结构样本的编号。")
    # 来源物体编号，例如 chair、car、ship。
    object_id: str = Field(description="来源物体编号，例如 chair、car、ship。")
    # 描述该结构外形的文本。当前小数据集用来源文件名充当说明。
    captions: list[str] = Field(description="描述该结构外形的文本。当前小数据集用来源文件名充当说明。")
    # 世界体素网格边长，默认与 BrickGPT 一样为 20。
    world_dim: int = Field(description="世界体素网格边长，默认与 BrickGPT 一样为 20。")
    # 结构中全部已摆放的榫卯块。
    blocks: list[SunmaoBlock] = Field(description="结构中全部已摆放的榫卯块。")
    # 结构中全部榫卯连接。
    connections: list[SunmaoConnection] = Field(description="结构中全部榫卯连接。")

    def to_txt(self) -> str:
        """把结构写成可训练的文本：先列零件，再列连接。"""
        block_lines = []
        for block in self.blocks:
            port_text = ",".join(
                f"{port.port_id}:{port.kind.value}:{port.face.value}:{port.face_offset_u}:{port.face_offset_v}"
                for port in block.ports
            )
            block_lines.append(
                f"{block.type_id} ({block.origin_x},{block.origin_y},{block.origin_z}) "
                f"{block.local_x_in_world.value} {block.local_y_in_world.value} {block.local_z_in_world.value} "
                f"[{port_text}]"
            )
        connection_lines = [
            f"{connection.connection_id} {connection.block_a_id}:{connection.port_a_id} "
            f"{connection.block_b_id}:{connection.port_b_id}"
            for connection in self.connections
        ]
        return "\n".join(block_lines + connection_lines) + "\n"


# 零件库沿用 mesh2brick 的平面尺寸，并补上对调后的朝向。高度默认 1 层体素。
BLOCK_LIBRARY: dict[str, SunmaoBlockType] = {
    "block_1x1x1": SunmaoBlockType(type_id="block_1x1x1", length=1, width=1, height=DEFAULT_BLOCK_HEIGHT),
    "block_1x2x1": SunmaoBlockType(type_id="block_1x2x1", length=1, width=2, height=DEFAULT_BLOCK_HEIGHT),
    "block_2x1x1": SunmaoBlockType(type_id="block_2x1x1", length=2, width=1, height=DEFAULT_BLOCK_HEIGHT),
    "block_1x4x1": SunmaoBlockType(type_id="block_1x4x1", length=1, width=4, height=DEFAULT_BLOCK_HEIGHT),
    "block_4x1x1": SunmaoBlockType(type_id="block_4x1x1", length=4, width=1, height=DEFAULT_BLOCK_HEIGHT),
    "block_1x6x1": SunmaoBlockType(type_id="block_1x6x1", length=1, width=6, height=DEFAULT_BLOCK_HEIGHT),
    "block_6x1x1": SunmaoBlockType(type_id="block_6x1x1", length=6, width=1, height=DEFAULT_BLOCK_HEIGHT),
    "block_1x8x1": SunmaoBlockType(type_id="block_1x8x1", length=1, width=8, height=DEFAULT_BLOCK_HEIGHT),
    "block_8x1x1": SunmaoBlockType(type_id="block_8x1x1", length=8, width=1, height=DEFAULT_BLOCK_HEIGHT),
    "block_2x2x1": SunmaoBlockType(type_id="block_2x2x1", length=2, width=2, height=DEFAULT_BLOCK_HEIGHT),
    "block_2x4x1": SunmaoBlockType(type_id="block_2x4x1", length=2, width=4, height=DEFAULT_BLOCK_HEIGHT),
    "block_4x2x1": SunmaoBlockType(type_id="block_4x2x1", length=4, width=2, height=DEFAULT_BLOCK_HEIGHT),
    "block_2x6x1": SunmaoBlockType(type_id="block_2x6x1", length=2, width=6, height=DEFAULT_BLOCK_HEIGHT),
    "block_6x2x1": SunmaoBlockType(type_id="block_6x2x1", length=6, width=2, height=DEFAULT_BLOCK_HEIGHT),
}
