from pathlib import Path

from flask import Flask, jsonify, request, send_file

app = Flask(__name__)
BASE_DIR = Path(__file__).resolve().parent
DOCUMENT = BASE_DIR / "simpleSdt.docx"

TOKEN = "test"


def authorized():
    return request.args.get("access_token") == TOKEN


@app.get("/wopi/files/1")
def check_file_info():
    if not authorized():
        return "Unauthorized", 401

    print("WOPI CheckFileInfo")

    return jsonify(
        BaseFileName=DOCUMENT.name,
        OwnerId="miniwopi",
        UserId="tester",
        UserFriendlyName="Tester",
        Size=DOCUMENT.stat().st_size,
        Version=str(DOCUMENT.stat().st_mtime_ns),
        UserCanWrite=True,
        SupportsUpdate=True,
    )


@app.get("/wopi/files/1/contents")
def get_file():
    if not authorized():
        return "Unauthorized", 401

    print("WOPI GetFile")

    return send_file(
        DOCUMENT,
        mimetype=(
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        ),
    )


@app.post("/wopi/files/1/contents")
def put_file():
    if not authorized():
        return "Unauthorized", 401

    print(f"WOPI PutFile: {len(request.data)} bytes")

    DOCUMENT.write_bytes(request.data)

    return jsonify(
        LastModifiedTime=str(DOCUMENT.stat().st_mtime_ns)
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8765, debug=True)
