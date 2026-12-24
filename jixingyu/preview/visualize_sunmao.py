"""生成榫卯结构的 Blender 场景图和 NetworkX 连接图。

本脚本可单独运行。输入 JSON 目录、输出目录和 Blender 启动脚本优先读环境变量，命令行参数可以覆盖它们。
NetworkX 图只保留节点和边，用来检查孤立块、漏连或连错。
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from models.structures import BLOCK_LIBRARY

# 默认读取刚生成的三个预览样本。环境变量为空时使用该路径。
DEFAULT_JSON_DIR = os.environ.get("SUNMAO_JSON_DIR") or str(PROJECT_ROOT / "datasets" / "sunmao_mesh_preview")
# 默认可视化输出目录。环境变量为空时写到 preview/sunmao_viz。
DEFAULT_OUTPUT_DIR = os.environ.get("SUNMAO_VIZ_DIR") or str(PROJECT_ROOT / "preview" / "sunmao_viz")
# Blender 启动脚本。环境变量为空时使用用户目录中的 WSL 安装。
DEFAULT_BLENDER = os.environ.get("SUNMAO_BLENDER") or "/home/redarcher/opt/blender/run_blender.sh"


def load_structure(json_path: str) -> dict:
    """读取一条榫卯结构 JSON，返回包含 blocks 和 connections 的字典。"""
    return json.loads(Path(json_path).read_text(encoding="utf-8"))


def block_center(block: dict) -> tuple[float, float, float]:
    """用零件原点和零件库尺寸计算几何中心。"""
    block_type = BLOCK_LIBRARY[block["type_id"]]
    return (
        block["origin_x"] + block_type.length / 2,
        block["origin_y"] + block_type.width / 2,
        block["origin_z"] + block_type.height / 2,
    )


def build_connection_graph(structure: dict) -> nx.Graph:
    """把零件建成节点、把榫卯连接建成边。节点坐标使用零件中心。"""
    graph = nx.Graph()
    for block in structure["blocks"]:
        center_x, center_y, center_z = block_center(block)
        graph.add_node(
            block["instance_id"],
            center_x=center_x,
            center_y=center_y,
            center_z=center_z,
            type_id=block["type_id"],
        )
    for connection in structure["connections"]:
        graph.add_edge(
            connection["block_a_id"],
            connection["block_b_id"],
            connection_id=connection["connection_id"],
            port_a_id=connection["port_a_id"],
            port_b_id=connection["port_b_id"],
        )
    return graph


def inspect_connection_graph(graph: nx.Graph) -> dict:
    """检查孤立块、指向缺失节点的边，以及重复连接。"""
    isolated_blocks = sorted(nx.isolates(graph))
    missing_nodes = []
    for block_a_id, block_b_id, edge_data in graph.edges(data=True):
        if block_a_id not in graph.nodes or block_b_id not in graph.nodes:
            missing_nodes.append(edge_data["connection_id"])
    duplicated_edges = []
    seen_pairs = set()
    for block_a_id, block_b_id in graph.edges():
        pair = tuple(sorted((block_a_id, block_b_id)))
        if pair in seen_pairs:
            duplicated_edges.append(pair)
        seen_pairs.add(pair)
    return {
        "node_count": graph.number_of_nodes(),
        "edge_count": graph.number_of_edges(),
        "connected_components": nx.number_connected_components(graph),
        "isolated_blocks": isolated_blocks,
        "missing_nodes": missing_nodes,
        "duplicated_edges": duplicated_edges,
    }


def render_blender_scene(structure: dict, graph: nx.Graph, output_dir: str) -> None:
    """调用 WSL 中的 Blender，生成半透明零件和中心连线组成的场景图。"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    json_path = output_path / f"{structure['object_id']}_structure.json"
    json_path.write_text(json.dumps(structure, ensure_ascii=False), encoding="utf-8")
    blender_script = Path(__file__).resolve().parent / "blender_render_sunmao.py"
    subprocess.run(
        [
            DEFAULT_BLENDER,
            "--background",
            "--python",
            str(blender_script),
            "--",
            str(json_path),
            str(output_path),
        ],
        check=True,
    )


def render_networkx_graph(graph: nx.Graph, output_png: str) -> None:
    """只绘制节点和边。节点位置取零件中心的 XY 投影，孤立块标成红色。"""
    node_positions = {
        node_id: (graph.nodes[node_id]["center_x"], graph.nodes[node_id]["center_y"])
        for node_id in graph.nodes
    }
    isolated_blocks = set(nx.isolates(graph))
    node_colors = ["#c0392b" if node_id in isolated_blocks else "#1f4e79" for node_id in graph.nodes]
    figure, axis = plt.subplots(figsize=(10, 8))
    nx.draw_networkx_edges(graph, node_positions, ax=axis, edge_color="#5d6d7e", width=1.2)
    nx.draw_networkx_nodes(graph, node_positions, ax=axis, node_color=node_colors, node_size=280)
    nx.draw_networkx_labels(graph, node_positions, ax=axis, font_size=7, font_color="white")
    axis.set_aspect("equal")
    axis.set_title(Path(output_png).stem)
    figure.tight_layout()
    figure.savefig(output_png, dpi=160)
    plt.close(figure)


def main() -> None:
    """读取样本 JSON，检查连接图，并分别导出 NetworkX 图和 Blender 场景图。"""
    args = parse_args()
    json_dir = Path(args.json_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    json_paths = sorted(path for path in json_dir.glob("*.json") if path.name != "dataset.jsonl")
    for json_path in json_paths:
        structure = load_structure(str(json_path))
        graph = build_connection_graph(structure)
        inspection = inspect_connection_graph(graph)
        inspect_path = output_dir / f"{structure['object_id']}_inspect.json"
        inspect_path.write_text(json.dumps(inspection, ensure_ascii=False, indent=2), encoding="utf-8")
        render_networkx_graph(graph, str(output_dir / f"{structure['object_id']}_graph.png"))
        render_blender_scene(structure, graph, str(output_dir))
        print(
            f"{structure['object_id']}: nodes={inspection['node_count']} edges={inspection['edge_count']} "
            f"components={inspection['connected_components']} isolated={inspection['isolated_blocks']}"
        )


def parse_args() -> argparse.Namespace:
    """读取命令行参数。未给出的项回退到环境变量或默认路径。"""
    parser = argparse.ArgumentParser(description="Visualize mortise-and-tenon structures with Blender and NetworkX.")
    parser.add_argument("--json_dir", type=str, default=DEFAULT_JSON_DIR, help="Directory containing structure JSON files.")
    parser.add_argument("--output_dir", type=str, default=DEFAULT_OUTPUT_DIR, help="Directory for rendered images and blend files.")
    return parser.parse_args()


if __name__ == "__main__":
    main()
