"""榫卯积木的零件、接口和摆放数据。

本模块只定义初步数据结构，不包含几何检查或装配逻辑。
头与槽使用全局统一尺寸；不同零件通过主体外形、接口数量和接口分布区分。
数据模型使用 Pydantic，便于后续按 JSON Schema 校验结构化输出。
"""

import os
from enum import Enum

from pydantic import BaseModel, Field


# 榫头和槽口的统一截面宽度，单位为格子。环境变量为空时取默认值。
JOINT_WIDTH = int(os.environ.get("SUNMAO_JOINT_WIDTH") or 1)
# 榫头和槽口的统一截面高度，单位为格子。环境变量为空时取默认值。
JOINT_HEIGHT = int(os.environ.get("SUNMAO_JOINT_HEIGHT") or 1)
# 榫头伸出长度，也是槽口切入深度，单位为格子。环境变量为空时取默认值。
JOINT_DEPTH = int(os.environ.get("SUNMAO_JOINT_DEPTH") or 1)
# 零件主体的默认截面边长，单位为格子。环境变量为空时取默认值。
DEFAULT_SECTION_SIZE = int(os.environ.get("SUNMAO_SECTION_SIZE") or 2)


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
    """零件上的一个接口，记录它是头还是槽，以及开在哪个面、哪个格子。"""

    # 接口在所属零件类型内的编号，例如 end_tenon_px。
    port_id: str = Field(description="接口在所属零件类型内的编号，例如 end_tenon_px。")
    # 接口种类，只能是榫头或槽口。
    kind: PortKind = Field(description="接口种类，只能是榫头或槽口。")
    # 接口所在的局部面。插入方向沿该面的外法向。
    face: Face = Field(description="接口所在的局部面。插入方向沿该面的外法向。")
    # 接口在该面上的第一个格子坐标。局部 +X 面和 -X 面上，该坐标沿局部 Y。
    face_offset_u: int = Field(description="接口在该面上的第一个格子坐标。局部 +X 面和 -X 面上，该坐标沿局部 Y。")
    # 接口在该面上的第二个格子坐标。局部 +X 面和 -X 面上，该坐标沿局部 Z。
    face_offset_v: int = Field(description="接口在该面上的第二个格子坐标。局部 +X 面和 -X 面上，该坐标沿局部 Z。")


class SunmaoBlockType(BaseModel, frozen=True):
    """零件库中的一种榫卯块，描述主体尺寸以及头、槽的数量和分布。"""

    # 零件类型编号，例如 beam_4_both_end_tenon。
    type_id: str = Field(description="零件类型编号，例如 beam_4_both_end_tenon。")
    # 主体沿局部 X 的长度，单位为格子。
    length: int = Field(description="主体沿局部 X 的长度，单位为格子。")
    # 主体沿局部 Y 的宽度，单位为格子。
    width: int = Field(description="主体沿局部 Y 的宽度，单位为格子。")
    # 主体沿局部 Z 的高度，单位为格子。
    height: int = Field(description="主体沿局部 Z 的高度，单位为格子。")
    # 该类型实际拥有的全部接口。数量和分布由这份列表决定。
    ports: list[Port] = Field(description="该类型实际拥有的全部接口。数量和分布由这份列表决定。")


class SunmaoBlock(BaseModel, frozen=True):
    """一块已经放到世界网格中的榫卯块，包含类型和三维位姿。"""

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


# 初步零件库。主体截面默认 2x2，接口截面默认 1x1，因此每个面上可以放下接口。
BLOCK_LIBRARY: dict[str, SunmaoBlockType] = {
    "beam_4_both_end_tenon": SunmaoBlockType(
        type_id="beam_4_both_end_tenon",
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
    "post_4_bottom_tenon": SunmaoBlockType(
        type_id="post_4_bottom_tenon",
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
    "block_2_end_tenon_top_mortise": SunmaoBlockType(
        type_id="block_2_end_tenon_top_mortise",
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
}
