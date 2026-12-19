// Modify: add hinting to glyph H of an existing TrueType font.
//   python3 truesharp.py examples/hint-H.ts \
//     --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
//     -o DejaVuSans-hinted.ttf
glyph("H") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
}
