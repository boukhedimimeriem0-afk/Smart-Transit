"""QR code generation. The QR code holds only the ticket_id text."""
import io

import qrcode


def ticket_qr_png(ticket_id: str) -> bytes:
    image = qrcode.make(ticket_id)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()
