from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import base64, struct, os, io
from PIL import Image

app = Flask(__name__, static_folder="frontend", static_url_path="")
CORS(app)

MAX_BYTES = 200_000  # 200 KB preview cap


def get_image_meta(img: Image.Image, file) -> dict:
    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    return {
        "filename": getattr(file, "filename", "upload"),
        "size_bytes": size,
        "size_human": _human_bytes(size),
        "width": img.width,
        "height": img.height,
        "mode": img.mode,
        "format": img.format or "unknown",
    }


def _human_bytes(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024
    return f"{n:.2f} TB"


def to_binary(data: bytes, bits_per_line: int, line_numbers: bool) -> str:
    bpl = bits_per_line // 8
    lines = []
    for i in range(0, len(data), bpl):
        chunk = data[i: i + bpl]
        bits = " ".join(f"{b:08b}" for b in chunk)
        prefix = f"{i:07d}: " if line_numbers else ""
        lines.append(prefix + bits)
    return "\n".join(lines)


def to_hex_dump(data: bytes, line_numbers: bool) -> str:
    lines = []
    for i in range(0, len(data), 16):
        chunk = data[i: i + 16]
        addr = f"{i:08x}: " if line_numbers else ""
        hex_part = " ".join(f"{b:02x}" for b in chunk).ljust(47)
        ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        lines.append(f"{addr}{hex_part}  |{ascii_part}|")
    return "\n".join(lines)


def to_decimal(data: bytes, bits_per_line: int, line_numbers: bool) -> str:
    bpl = bits_per_line // 8
    lines = []
    for i in range(0, len(data), bpl):
        chunk = data[i: i + bpl]
        nums = " ".join(f"{b:3d}" for b in chunk)
        prefix = f"{i:06d}: " if line_numbers else ""
        lines.append(prefix + nums)
    return "\n".join(lines)


def to_base64_output(data: bytes) -> str:
    b64 = base64.b64encode(data).decode()
    return "\n".join(b64[i: i + 76] for i in range(0, len(b64), 76))


def bit_stats(data: bytes) -> dict:
    ones = sum(bin(b).count("1") for b in data)
    total_bits = len(data) * 8
    zeros = total_bits - ones
    return {
        "total_bytes": len(data),
        "total_bits": total_bits,
        "ones": ones,
        "zeros": zeros,
        "bit_density": round(ones / total_bits * 100, 2) if total_bits else 0,
    }


@app.route("/")
def index():
    return send_from_directory("frontend", "index.html")


@app.route("/api/convert", methods=["POST"])
def convert():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["image"]
    fmt = request.form.get("format", "binary")
    bits_per_line = int(request.form.get("bits_per_line", 16))
    line_numbers = request.form.get("line_numbers", "true").lower() == "true"
    max_bytes = min(int(request.form.get("max_bytes", 512)), MAX_BYTES)

    try:
        raw = file.read()
        img = Image.open(io.BytesIO(raw))
        img.verify()  # sanity check
        img = Image.open(io.BytesIO(raw))  # reopen after verify
    except Exception as e:
        return jsonify({"error": f"Invalid image: {str(e)}"}), 400

    file.seek(0)
    meta = get_image_meta(img, file)
    data = raw[:max_bytes]
    truncated = len(raw) > max_bytes

    if fmt == "binary":
        output = to_binary(data, bits_per_line, line_numbers)
    elif fmt == "hex":
        output = to_hex_dump(data, line_numbers)
    elif fmt == "decimal":
        output = to_decimal(data, bits_per_line, line_numbers)
    elif fmt == "base64":
        output = to_base64_output(data)
    else:
        return jsonify({"error": "Unknown format"}), 400

    stats = bit_stats(data)
    if truncated:
        output += f"\n\n\u2026 [truncated \u2014 showing first {len(data)} of {len(raw)} bytes]"

    return jsonify({
        "output": output,
        "meta": meta,
        "stats": stats,
        "truncated": truncated,
        "format": fmt,
    })


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "version": "1.0.0"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
