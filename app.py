from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import qrcode
import io
import base64
import uvicorn

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def main(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "qr_image": "",
        "input_text": "",
        "error_level": "M",
        "box_size": "10",
        "border_size": "4"
    })


@app.post("/", response_class=HTMLResponse)
async def generate_qr(
    request: Request,
    input_text: str = Form(""),
    error_level: str = Form("M"),
    box_size: str = Form("10"),
    border_size: str = Form("4")
):
    qr_image = ""

    if input_text.strip():
        # Map error correction level
        error_correction_map = {
            "L": qrcode.constants.ERROR_CORRECT_L,
            "M": qrcode.constants.ERROR_CORRECT_M,
            "Q": qrcode.constants.ERROR_CORRECT_Q,
            "H": qrcode.constants.ERROR_CORRECT_H,
        }
        error_correction = error_correction_map.get(error_level, qrcode.constants.ERROR_CORRECT_M)

        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=error_correction,
            box_size=int(box_size),
            border=int(border_size),
        )
        qr.add_data(input_text.strip())
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        # Convert to base64 for inline display
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        qr_image = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return templates.TemplateResponse("index.html", {
        "request": request,
        "qr_image": qr_image,
        "input_text": input_text,
        "error_level": error_level,
        "box_size": box_size,
        "border_size": border_size
    })


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
