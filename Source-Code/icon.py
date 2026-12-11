from PIL import Image, ImageDraw

im = Image.new("RGBA", (256, 256))
d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, 255, 255), 50, "#245cca")
for i, h in enumerate([65, 135, 95, 170]):
    d.rounded_rectangle((42 + i * 47, 213 - h, 70 + i * 47, 213), 13, "white")
im.save("Source-Code/logo.ico")
