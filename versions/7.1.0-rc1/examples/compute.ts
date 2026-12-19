// Turing-complete play: tape + loop + function, result drives hinting.
tape<int, 8> t;
fpgm {
  fn dbl(p: int) -> int { return p * 2; }
}
prep {
  t[0] = dbl(21);
}
glyph("H") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
  compute {
    var x: int = t[0] + 1;
    while (x > 0) { x = x - 1; }
  }
}
