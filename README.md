# 🔢 BinView — Image Binary Viewer

A **Python (Flask) + Vanilla JS** web app that converts any image into its raw binary representation. Built for ML engineers who need to inspect raw byte data, file headers, hex dumps, and bit distributions.

---

## Features

- **4 output formats:** Binary (`01010101`), Hex Dump (xxd-style), Decimal bytes, Base64
- **Metadata panel:** filename, file size, dimensions, color mode, format
- **Bit statistics:** 1-bit count, 0-bit count, bit density %
- **Magic byte inspection:** See file signatures (PNG: `89 50 4E 47`, JPEG: `FF D8 FF`, etc.)
- **Configurable:** bits per line, max byte preview limit, line numbers toggle
- **Copy to clipboard / Download as `.txt`**
- **Dark / Light mode**

---

## Quickstart

### 1. Clone

```bash
git clone https://github.com/sharvinvarghese/image-binary-viewer.git
cd image-binary-viewer
```

### 2. Set up Python env

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\\Scripts\\activate
pip install -r requirements.txt
```

### 3. Run

```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000)

---

## API

### `POST /api/convert`

**Form fields:**

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `image` | file | required | Image file (PNG, JPG, BMP, WEBP, GIF) |
| `format` | string | `binary` | `binary` \| `hex` \| `decimal` \| `base64` |
| `bits_per_line` | int | `16` | Bits per line (8/16/32/64) |
| `line_numbers` | bool | `true` | Include line/address numbers |
| `max_bytes` | int | `512` | Max bytes to process (cap: 200000) |

**curl example:**

```bash
curl -X POST http://localhost:5000/api/convert \
  -F "image=@photo.png" \
  -F "format=hex" \
  -F "max_bytes=256"
```

**Response:**

```json
{
  "output": "00000000: 89 50 4e 47 0d 0a 1a 0a ...",
  "meta": { "filename": "photo.png", "width": 512, "height": 512, "mode": "RGB", "format": "PNG", "size_human": "200.0 KB" },
  "stats": { "total_bytes": 256, "total_bits": 2048, "ones": 1024, "zeros": 1024, "bit_density": 50.0 },
  "truncated": true
}
```

### `GET /api/health`

```json
{ "status": "ok", "version": "1.0.0" }
```

---

## ML Use Cases

- **Inspect magic bytes** — identify file formats from raw headers
- **Bit density analysis** — compressed images have higher entropy (~50%)
- **Steganography research** — examine LSB patterns
- **Byte-level model preprocessing** — feed raw bytes to transformers

---

## Project Structure

```
image-binary-viewer/
├── app.py               ← Flask backend
├── requirements.txt
├── README.md
└── frontend/
    └── index.html       ← Single-page frontend
```

---

## License

MIT
