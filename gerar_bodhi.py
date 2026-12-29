"""Converte o USDZ da figueira-sagrada para as malhas nativas do Santos3D."""
from hashlib import sha1
from io import BytesIO
from math import ceil
from pathlib import Path
import zipfile

from PIL import Image, ImageOps
from pxr import Usd, UsdGeom, UsdShade

from exportar_malha import salvar

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "referencias/arvores/Peepal_Tree.usdz"
ATLAS = BASE / "dados/bodhi.png"
TEXTURES = {
    "Material_0": ("0/Material_0_baseColor.jpg", None),
    "Material_001": ("0/Material.001_baseColor_cutoff154.png", 154),
    "Material_002": ("0/Material.002_baseColor_cutoff139.png", 139),
    "Material_003": ("0/Material.003_baseColor_cutoff156.png", 156),
}

CELL = 512
PADDING = 4
MAX_VERTICES = 30_000
TARGET_HEIGHT = 10.0
NEAR_VOXEL = 0.18
MID_VOXEL = 0.40
MID_LEAF_STEP = 8


def bound_material(prim):
    material, _ = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()
    if not material:
        raise ValueError(f"Malha sem material: {prim.GetPath()}")
    name = material.GetPrim().GetName()
    if name not in TEXTURES:
        raise ValueError(f"Material não reconhecido em {prim.GetPath()}: {name}")
    return name


def build_atlas(archive):
    atlas = Image.new("RGBA", (CELL * 2, CELL * 2), (0, 0, 0, 0))
    placements = {}
    for index, (name, (texture_path, cutoff)) in enumerate(TEXTURES.items()):
        texture = Image.open(BytesIO(archive.read(texture_path))).convert("RGBA")
        if cutoff is not None:
            alpha = texture.getchannel("A")
            texture.putalpha(alpha.point(lambda value: 255 if value >= cutoff else 0))
        max_size = CELL - PADDING * 2
        scale = min(max_size / texture.width, max_size / texture.height)
        size = (max(1, round(texture.width * scale)),
                max(1, round(texture.height * scale)))
        texture = ImageOps.flip(texture.resize(size, Image.Resampling.LANCZOS))
        column, row = index % 2, index // 2
        left = column * CELL + (CELL - size[0]) // 2
        top = row * CELL + (CELL - size[1]) // 2
        atlas.alpha_composite(texture, (left, top))
        placements[name] = (left, top, size[0], size[1])
    return atlas, placements


def uv_primvar(prim):
    primvars = UsdGeom.PrimvarsAPI(prim)
    for name in ("st0", "st"):
        primvar = primvars.GetPrimvar(name)
        if primvar and primvar.HasValue():
            return (primvar.ComputeFlattened(), primvar.GetInterpolation())
    raise ValueError(f"Malha sem coordenadas UV: {prim.GetPath()}")


def mapped_uv(uv, placement, atlas_size):
    left, top, width, height = placement
    u = min(1.0, max(0.0, float(uv[0])))
    v = min(1.0, max(0.0, float(uv[1])))
    return ((left + u * width) / atlas_size,
            (top + v * height) / atlas_size)


def game_point(point, meters_per_unit, scale, center_x, min_y, center_z):
    return ((point[0] - center_x) * meters_per_unit * scale,
            (point[2] - center_z) * meters_per_unit * scale,
            (point[1] - min_y) * meters_per_unit * scale)


def simplify_points(points, voxel):
    buckets = {}
    cluster_ids = []
    centers = []
    counts = []
    for point in points:
        key = tuple(round(axis / voxel) for axis in point)
        cluster = buckets.get(key)
        if cluster is None:
            cluster = len(centers)
            buckets[key] = cluster
            centers.append([0.0, 0.0, 0.0])
            counts.append(0)
        cluster_ids.append(cluster)
        for axis in range(3):
            centers[cluster][axis] += point[axis]
        counts[cluster] += 1
    for cluster, count in enumerate(counts):
        centers[cluster] = tuple(value / count for value in centers[cluster])
    return cluster_ids, centers


def leaf_selected(path):
    return int.from_bytes(sha1(str(path).encode()).digest()[:4], "big") % MID_LEAF_STEP == 0


def convert_lod(meshes, cache, placements, atlas_size,
                meters_per_unit, scale, center_x, min_y, center_z, voxel, leaf_step):
    vertices = []
    counts = {"Material_0": 0, "leaves": 0}
    for prim in meshes:
        material = bound_material(prim)
        if material != "Material_0" and leaf_step > 1 and not leaf_selected(prim.GetPath()):
            continue

        mesh = UsdGeom.Mesh(prim)
        transform = cache.GetLocalToWorldTransform(prim)
        points = [game_point(transform.Transform(point), meters_per_unit, scale,
                             center_x, min_y, center_z)
                  for point in mesh.GetPointsAttr().Get()]
        cluster_ids = None
        cluster_centers = None
        if material == "Material_0":
            cluster_ids, cluster_centers = simplify_points(points, voxel)

        uvs, interpolation = uv_primvar(prim)
        face_counts = mesh.GetFaceVertexCountsAttr().Get()
        face_indices = mesh.GetFaceVertexIndicesAttr().Get()
        face_offset = 0
        index_offset = 0
        seen = set()
        for face_index, face_count in enumerate(face_counts):
            face = face_indices[index_offset:index_offset + face_count]
            index_offset += face_count
            for corner in range(1, face_count - 1):
                source_corners = (0, corner + 1, corner)
                point_indices = [face[i] for i in source_corners]
                if cluster_ids is None:
                    positions = [points[index] for index in point_indices]
                else:
                    clusters = [cluster_ids[index] for index in point_indices]
                    if len(set(clusters)) < 3:
                        continue
                    key = tuple(sorted(clusters))
                    if key in seen:
                        continue
                    seen.add(key)
                    positions = [cluster_centers[index] for index in clusters]

                triangle = []
                for source_corner, point_index, position in zip(
                        source_corners, point_indices, positions):
                    if interpolation == UsdGeom.Tokens.faceVarying:
                        uv = uvs[face_offset + source_corner]
                    elif interpolation in (UsdGeom.Tokens.vertex, UsdGeom.Tokens.varying):
                        uv = uvs[point_index]
                    elif interpolation == UsdGeom.Tokens.uniform:
                        uv = uvs[face_index]
                    else:
                        raise ValueError(
                            f"Interpolação UV não suportada em {prim.GetPath()}: {interpolation}")
                    u, v = mapped_uv(uv, placements[material], atlas_size)
                    triangle.append((*position, u, v, 255, 255, 255, 255))
                vertices.extend(triangle)
                counts["Material_0" if material == "Material_0" else "leaves"] += 1
            face_offset += face_count
    if not vertices:
        raise RuntimeError("A conversão da árvore não produziu triângulos.")
    return vertices, counts


def save_model(vertices, part_count, label, atlas_bytes, mesh_path, glb_path):
    chunks = [vertices[offset:offset + MAX_VERTICES]
              for offset in range(0, len(vertices), MAX_VERTICES)]
    if len(chunks) > part_count:
        raise RuntimeError(f"A malha {label} exige {len(chunks)} partes; aumente part_count.")
    parts = {}
    centers = {}
    for index in range(part_count):
        name = f"Peepal Tree {label} {index + 1:02d}"
        part = chunks[index] if index < len(chunks) else []
        parts[name] = part
        if part:
            centers[name] = tuple((min(vertex[axis] for vertex in part) +
                                   max(vertex[axis] for vertex in part)) / 2
                                  for axis in range(3))
        else:
            centers[name] = (0, 0, 0)
    salvar(parts, centers, atlas_bytes, mesh_path, glb_path, alpha_mask=True)


def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(f"Modelo USDZ ausente: {SOURCE}")
    stage = Usd.Stage.Open(str(SOURCE))
    if not stage:
        raise RuntimeError(f"Não foi possível abrir o modelo: {SOURCE}")
    if UsdGeom.GetStageUpAxis(stage) != UsdGeom.Tokens.y:
        raise ValueError("O conversor espera um modelo USD com eixo Y para cima.")

    meshes = [prim for prim in stage.Traverse() if prim.IsA(UsdGeom.Mesh)]
    if not meshes:
        raise RuntimeError("O USDZ não contém malhas.")
    cache = UsdGeom.XformCache(Usd.TimeCode.Default())
    meters_per_unit = UsdGeom.GetStageMetersPerUnit(stage)
    if meters_per_unit <= 0:
        raise ValueError("A escala em metros do USDZ é inválida.")

    min_x = min_y = min_z = float("inf")
    max_x = max_y = max_z = float("-inf")
    for prim in meshes:
        transform = cache.GetLocalToWorldTransform(prim)
        for point in UsdGeom.Mesh(prim).GetPointsAttr().Get():
            point = transform.Transform(point)
            min_x, max_x = min(min_x, point[0]), max(max_x, point[0])
            min_y, max_y = min(min_y, point[1]), max(max_y, point[1])
            min_z, max_z = min(min_z, point[2]), max(max_z, point[2])
    if max_y <= min_y:
        raise ValueError("A árvore USDZ não tem altura válida.")

    scale = TARGET_HEIGHT / ((max_y - min_y) * meters_per_unit)
    center_x, center_z = (min_x + max_x) / 2, (min_z + max_z) / 2
    with zipfile.ZipFile(SOURCE) as archive:
        atlas, placements = build_atlas(archive)
        ATLAS.parent.mkdir(parents=True, exist_ok=True)
        atlas.save(ATLAS)
        atlas_bytes = BytesIO()
        atlas.save(atlas_bytes, format="PNG")

        for label, voxel, leaf_step, part_count, mesh_name in (
                ("near", NEAR_VOXEL, 1, 3, "bodhi"),
                ("mid", MID_VOXEL, MID_LEAF_STEP, 1, "bodhi-mid")):
            vertices, counts = convert_lod(
                meshes, cache, placements, atlas.width,
                meters_per_unit, scale, center_x, min_y, center_z, voxel, leaf_step)
            save_model(
                vertices, part_count, label, atlas_bytes.getvalue(),
                BASE / f"dados/{mesh_name}.bin",
                BASE / f"referencias/arvores/Peepal_Tree_{label.capitalize()}.glb")
            print(f"Bodhi {label}: {len(vertices) // 3} triângulos "
                  f"({counts['Material_0']} tronco/galhos, {counts['leaves']} folhas), "
                  f"{ceil(len(vertices) / MAX_VERTICES)} partes.")


if __name__ == "__main__":
    main()
