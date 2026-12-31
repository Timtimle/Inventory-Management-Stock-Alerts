import csv
import io
import json
import os
import textwrap
import unicodedata
from datetime import datetime, timezone


FIELDS = ("sku", "name", "quantity", "threshold", "status")


MAX_SAMPLE_SKUS = 10000


def sample_inventory(count):
    """Generate a repeatable data set: in every 50 SKUs, 1 is out of stock and 9 are low."""
    if not 1 <= count <= MAX_SAMPLE_SKUS:
        raise ValueError(f"SAMPLE_SKU_COUNT must be between 0 and {MAX_SAMPLE_SKUS}")
    return [(f"SKU{number:05d}", f"S\u1ea3n ph\u1ea9m m\u1eabu {number:05d}", number % 50, 10)
            for number in range(1, count + 1)]


def load_inventory():
    """Return rows as (sku, name, quantity, threshold) from the configured source."""
    count = int(os.environ.get("SAMPLE_SKU_COUNT") or 0)
    if count:
        return sample_inventory(count)
    return [
        ("SKU001", "USB-C Cable", 3, 5),
        ("SKU002", "Laptop Stand", 18, 5),
        ("SKU003", "Wireless Mouse", 0, 4),
        ("SKU004", "HDMI Adapter", 5, 5),
    ]


def report_rows(items):
    return [
        (sku, name, quantity, threshold,
         "OUT_OF_STOCK" if quantity == 0 else "LOW_STOCK" if quantity < threshold else "IN_STOCK")
        for sku, name, quantity, threshold in sorted(items)
    ]


def csv_report(rows):
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(FIELDS)
    writer.writerows(rows)
    return output.getvalue().encode("utf-8-sig")


def pdf_report(rows):
    # Base-14 Courier requires no package or font upload in the Learner Lab.
    # CSV preserves the original Unicode fields.
    widths = (16, 25, 10, 10, 14)
    contents = []
    for row in rows:
        cells = []
        for value, width in zip(row, widths):
            value = str(value).replace("\u0111", "d").replace("\u0110", "D")
            # Remove combining accents before encoding and keep long values on continuation lines.
            value = unicodedata.normalize("NFKD", value)
            value = "".join(char for char in value if not unicodedata.combining(char))
            value = value.encode("ascii", "replace").decode("ascii")
            cells.append(textwrap.wrap(value, width=width) or [""])
        for index in range(max(map(len, cells))):
            contents.append(" ".join(
                (cell[index] if index < len(cell) else "").ljust(width)
                for cell, width in zip(cells, widths)
            ))

    pages = [contents[index:index + 45] for index in range(0, len(contents), 45)] or [[]]
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>"]
    page_refs = []
    for page_number, page_lines in enumerate(pages, 1):
        page_id = len(objects) + 1
        page_refs.append(f"{page_id} 0 R")
        lines = [f"Inventory stock report | Page {page_number}/{len(pages)}", "",
                 "SKU              Product                   Quantity   Threshold  Status",
                 "-" * 79, *page_lines]
        escaped = [line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") for line in lines]
        commands = "BT /F1 10 Tf 12 TL 36 752 Td\n"
        commands += "\n".join(f"({line}) Tj T*" for line in escaped) + "\nET"
        stream = commands.encode("ascii")
        objects.extend([
            (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
             f"/Resources << /Font << /F1 3 0 R >> >> /Contents {page_id + 1} 0 R >>").encode(),
            f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream",
        ])
    objects[1] = f"<< /Type /Pages /Count {len(pages)} /Kids [{' '.join(page_refs)}] >>".encode()
    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number, obj in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return bytes(pdf)


def handler(event, context):
    import boto3

    scheduled = event.get("source") == "aws.events"
    if (os.environ["ENVIRONMENT"] == "dev" and not scheduled
            and event.get("force_error") is True):
        raise RuntimeError("Controlled dev monitoring test")
    rows = report_rows(load_inventory())
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    prefix = f"reports/{timestamp}-{context.aws_request_id}"
    bucket = os.environ["REPORT_BUCKET"]
    s3 = boto3.client("s3")
    reports = {
        "csv": (csv_report(rows), "text/csv; charset=utf-8"),
        "pdf": (pdf_report(rows), "application/pdf"),
    }
    keys = {}
    for format_name, (body, content_type) in reports.items():
        key = f"{prefix}.{format_name}"
        s3.put_object(Bucket=bucket, Key=key, Body=body, ContentType=content_type,
                      ServerSideEncryption="AES256")
        keys[format_name] = key
    result = {
        "source": "aws.events" if scheduled else "manual",
        "event_id": event.get("id") if scheduled else None,
        "request_id": context.aws_request_id,
        "bucket": bucket,
        "rows": len(rows),
        "keys": keys,
    }
    print(json.dumps(result))
    return result
