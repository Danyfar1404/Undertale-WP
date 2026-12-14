"""Rasterize the bundled OFL-licensed Selawik into a small UI-only atlas."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root = Path(__file__).resolve().parents[1]
font = ImageFont.truetype(str(root / 'windowsphone81/assets/font/selawk.ttf'), 28)
im = Image.new('L', (512, 512))
d = ImageDraw.Draw(im)
glyphs = []
for i, code in enumerate(range(32, 127)):
    x, y = (i % 16) * 32, (i // 16) * 48
    ch = chr(code)
    advance = round(font.getlength(ch))
    d.text((x, y), ch, font=font, fill=255)
    glyphs.append((x, y, min(32, advance + 2), 40, advance))
out = root / 'src/winphone81/metro_font.h'
pixels = list(im.tobytes())
lines = ['#ifndef WP_METRO_FONT_H', '#define WP_METRO_FONT_H',
    'static const unsigned char wpMetroPixels[512 * 512] = {']
lines += [','.join(map(str, pixels[n:n+64])) + ',' for n in range(0, len(pixels), 64)]
lines += ['};', 'static const unsigned short wpMetroGlyphs[95][5] = {']
lines += ['{' + ','.join(map(str, g)) + '},' for g in glyphs]
lines += ['};', '#endif']
out.write_text('\n'.join(lines) + '\n')
im.save(root.parent / 'device-debug/metro-font.png')
print('Generated Selawik atlas:', out)
