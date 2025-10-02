import fitz  # PyMuPDF
import sys

if len(sys.argv) < 3:
    print("Usage: uv run pdf_darkmode.py input.pdf output.pdf")
    sys.exit(1)

infile, outfile = sys.argv[1], sys.argv[2]

doc = fitz.open(infile)

for page in doc:
    rect = page.rect

    # 1. Paint background black
    shape = page.new_shape()
    shape.draw_rect(rect)
    shape.finish(fill=(0, 0, 0))  # solid black background
    shape.commit()

    # 2. Re-draw text in white
    tp = page.get_textpage()
    tw = fitz.TextWriter(page.rect, color=(1, 1, 1))  # Set white color for all text
    for b in tp.extractDICT()["blocks"]:
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                try:
                    # Try to create a font object from the font name
                    font_obj = fitz.Font(s["font"])
                except:
                    # Fall back to default font if font creation fails
                    font_obj = fitz.Font("helv")
                
                tw.append(
                    (s["bbox"][0], s["bbox"][1]),
                    s["text"],
                    font=font_obj,
                    fontsize=s["size"]
                )
    tw.write_text(page)

    # 3. Recolor vector drawings
    drawings = page.get_drawings()
    for d in drawings:
        color = (0.7, 0.7, 0.7)  # light gray
        # Reconstruct the drawing using individual drawing commands
        shape = page.new_shape()
        for item in d["items"]:
            cmd = item[0]
            if cmd == "l":  # line
                shape.draw_line(item[1], item[2])
            elif cmd == "c":  # curve (Bezier)
                shape.draw_bezier(item[1], item[2], item[3], item[4])
            elif cmd == "m":  # move to
                pass  # Skip move commands as they're handled automatically
        
        # Apply styling
        fill_color = color if d.get("fill") else None
        stroke_color = color if not d.get("fill") or d.get("color") else None
        width = d.get("width", 1) if stroke_color else 0
        
        shape.finish(
            color=stroke_color,
            fill=fill_color,
            width=width
        )
        shape.commit()

# Save new PDF
doc.save(outfile)
doc.close()
print(f"Saved dark mode PDF as '{outfile}'")