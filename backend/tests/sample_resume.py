"""Hand-crafted minimal PDF (no third-party generator dependency) containing a
plain resume, used by tests and manual end-to-end runs."""

PAGE_TEXT = """Anaya Sharma
anaya.sharma@example.com | +91 90000 11111

SKILLS
Python, PyTorch, SQL, Docker, FastAPI, RAG, vector databases

EXPERIENCE
ML Engineer, Acme Corp, 2023-2025
Built RAG pipelines over 80k documents with FAISS and BM25 hybrid retrieval.
Deployed models with Docker and FastAPI, p99 latency under 200 ms.

EDUCATION
B.Tech in Computer Science, Example Institute of Technology, 2019-2023
"""


def _escape(text: str) -> str:
    return text.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")


def build_sample_resume_pdf() -> bytes:
    lines = PAGE_TEXT.split("\n")
    # Simple Tj stream: 14pt Helvetica, one line per resume line.
    content = ["BT /F1 14 Tf 72 760 Td 16 TL"]
    for line in lines:
        content.append(f"({_escape(line)}) Tj T*")
    content.append("ET")
    stream = "\n".join(content).encode("latin-1")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]

    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref_pos = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for off in offsets[1:]:
        out += f"{off:010d} 00000 n \n".encode()
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode()
    )
    return bytes(out)
