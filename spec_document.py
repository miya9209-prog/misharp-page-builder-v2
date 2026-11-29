import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from docx import Document

MAX_DOCUMENT = 12 * 1024 * 1024
FIELDS = {
    "product_name": ("상품명", "제품명"),
    "color": ("컬러", "색상"),
    "size": ("사이즈", "판매 사이즈"),
    "material": ("소재", "혼용률", "혼용율", "소재 혼용률", "소재 혼용율"),
    "material_desc_raw": ("소재설명", "원단 특징"),
    "country": ("제조국", "원산지"),
    "measurements": ("실측", "실측사이즈", "실측 사이즈", "상의 실측사이즈", "하의 실측사이즈", "원피스 실측사이즈"),
    "detail_tip": ("디테일 특징", "디테일"),
    "fit": ("핏/실루엣", "핏", "실루엣"),
    "appeal_points": ("주요 어필 포인트", "어필 포인트"),
    "try_on": ("착용 메모", "실착 메모"),
    "etc": ("기타 특징", "기타"),
    "washing": ("세탁방법", "세탁법"),
}
LABELS = {label.replace(" ", ""): field for field, aliases in FIELDS.items() for label in aliases}


def extract_document(name, content):
    if len(content) > MAX_DOCUMENT:
        raise ValueError("상품 파일은 12MB까지 읽을 수 있습니다.")
    suffix = Path(name).suffix.lower()
    if suffix == ".txt":
        try:
            return content.decode("utf-8-sig")
        except UnicodeDecodeError:
            return content.decode("cp949")
    if suffix == ".hwp":
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "spec.hwp"
            path.write_bytes(content)
            cli = Path(sys.executable).with_name("hwp5txt")
            result = subprocess.run([str(cli), str(path)], capture_output=True, timeout=25, check=True)
            return result.stdout.decode("utf-8")
    if suffix in (".hwpx", ".docx"):
        with ZipFile(io.BytesIO(content)) as archive:
            if sum(item.file_size for item in archive.infolist()) > 64 * 1024 * 1024:
                raise ValueError("문서를 펼친 크기가 너무 큽니다.")
            if suffix == ".hwpx":
                sections = sorted(
                    (name for name in archive.namelist() if re.fullmatch(r"Contents/section\d+\.xml", name)),
                    key=lambda name: int(re.search(r"\d+", name).group()),
                )
                return "\n".join(hwpx_lines(ElementTree.fromstring(archive.read(name))) for name in sections)
        document = Document(io.BytesIO(content))
        lines = []
        for block in document.iter_inner_content():
            if hasattr(block, "rows"):
                lines.extend(" | ".join(cell.text.replace("\n", " ") for cell in row.cells) for row in block.rows)
            else:
                lines.append(block.text)
        return "\n".join(lines)
    raise ValueError("HWP, HWPX, DOCX 또는 TXT 파일을 올려 주세요.")


def hwpx_lines(root):
    def tag(node):
        return node.tag.rsplit("}", 1)[-1]

    def paragraphs(node):
        for child in node:
            kind = tag(child)
            if kind == "tbl":
                for row in child:
                    if tag(row) == "tr":
                        yield " | ".join(" ".join(paragraphs(cell)) for cell in row if tag(cell) == "tc")
            elif kind == "p":
                chunks = [item.text or "" for run in child if tag(run) == "run" for item in run if tag(item) == "t"]
                if any(chunks):
                    yield "".join(chunks)
                for run in child:
                    yield from paragraphs(run)
            else:
                yield from paragraphs(child)

    return "\n".join(paragraphs(root))


def split_products(text):
    products = []
    current = {}
    active = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        match = re.match(r"^\s*([가-힣 /]+?)\s*[:：|]\s*(.*)$", line)
        field = LABELS.get(match.group(1).replace(" ", "")) if match else LABELS.get(line.replace(" ", ""))
        if field:
            if field == "product_name" and current.get("product_name"):
                products.append(current)
                current = {}
            active = field
            value = match.group(2).strip() if match else ""
        else:
            value = line
        key = active or "etc"
        if value:
            current[key] = "\n".join(filter(None, (current.get(key), value)))
    if current:
        products.append(current)
    return products


def export_hwpx(text):
    from hwpx import HwpxDocument

    document = HwpxDocument.new()
    for line in text.splitlines():
        document.add_paragraph(line)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()
