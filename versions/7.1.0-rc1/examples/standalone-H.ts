// Standalone with real outlines (spec 1.1.2 outline input):
//   python3 truesharp.py examples/standalone-H.ts \
//     --outline-json examples/outline-H.json -o H.ttf
//   python3 truesharp.py examples/standalone-H.ts \
//     --outline-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
//     -o H.ttf
// Without outline input, standalone glyphs use the reference
// model's placeholder contour, not a drawn letterform.
glyph("H") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
}
glyph("space") {}
