"""Build a new set of artificial calibration files in an empty directory."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import sys

from PIL import Image, ImageDraw, TiffImagePlugin
from pypdf import PdfWriter
from pypdf.xmp import XmpInformation
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject as Name


def document(dest, xmp=False):
    writer = PdfWriter()
    page = writer.add_blank_page(width=480, height=240)
    font = DictionaryObject({
        Name("/Type"): Name("/Font"), Name("/Subtype"): Name("/Type1"),
        Name("/BaseFont"): Name("/Helvetica"),
    })
    page[Name("/Resources")] = DictionaryObject({
        Name("/Font"): DictionaryObject({Name("/F1"): font})
    })
    content = DecodedStreamObject()
    content.set_data(
        b"0.04 0.13 0.22 rg 0 0 480 240 re f "
        b"0.32 0.90 0.80 rg BT /F1 14 Tf 32 180 Td (RECONTRACE    /    FIXTURE 01) Tj "
        b"1 1 1 rg /F1 28 Tf 0 -60 Td (Synthetic release note) Tj "
        b"/F1 13 Tf 0 -54 Td (Inspect the document properties before sharing.) Tj ET"
    )
    page[Name("/Contents")] = writer._add_object(content)
    writer.add_metadata({
        "/Author": r"C:\Users\Fixture-07\Drafts",
        "/Creator": "Imaginary Editor 4.2", "/Producer": "Fixture Lab 1.0",
        "/CreationDate": "D:20250110120000Z", "/ModDate": "D:20250108160000Z",
    })
    if xmp:
        packet = XmpInformation.create()
        packet.dc_creator = ["Fixture Studio"]
        packet.pdf_producer = "Training Press 2.0"
        packet.xmp_create_date = datetime(2025, 1, 10, 12, tzinfo=timezone.utc)
        packet.xmp_modify_date = datetime(2025, 1, 11, 10, tzinfo=timezone.utc)
        writer.xmp_metadata = packet
    with dest.open("xb") as f:
        writer.write(f)


def calibration_card(dest, location=False):
    image = Image.new("RGB", (480, 240), "#0b2138")
    pen = ImageDraw.Draw(image)
    for x, color in enumerate(("#56e6ca", "#fff3c7", "#fc876f", "#629fe3")):
        pen.rectangle((28 + 108*x, 28, 127 + 108*x, 140), fill=color)
    pen.text((28, 165), "RECONTRACE / SYNTHETIC TEST CARD", font_size=20)
    pen.text((28, 196), "Fictional data / No real camera", font_size=14)
    exif = Image.Exif()
    if dest.suffix != ".png":
        exif[272] = "ExampleCam-Z"
        exif[305] = "MockStudio 8.0"
        exif[306] = "2025:01:09 10:11:12"
        exif[36867] = "2025:01:09 10:10:00"
    if location:
        rational = TiffImagePlugin.IFDRational
        exif[34853] = {
            1: "S", 2: tuple(map(rational, (0, 0, 36))),
            3: "W", 4: tuple(map(rational, (0, 1, 12))),
        }
    with dest.open("xb") as f:
        image.save(f, format={".jpg": "JPEG", ".tiff": "TIFF", ".png": "PNG"}[dest.suffix],
                   exif=exif, compression="tiff_deflate")


def main():
    directory = Path(sys.argv[1])
    directory.mkdir(exist_ok=False)
    document(directory / "note.pdf")
    document(directory / "packet.pdf", xmp=True)
    for name in ("card.jpg", "proof.tiff", "clean.png"):
        calibration_card(directory / name, name == "card.jpg")
    (directory / "broken.pdf").write_bytes(b"SYNTHETIC: truncated fixture\n")
    for path in sorted(directory.iterdir()):
        print(f'    "{path.name}": "{sha256(path.read_bytes()).hexdigest()}",')


if __name__ == "__main__":
    main()
