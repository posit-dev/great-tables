# types.FontStackName

A font stack's name.

`types.FontStackName: TypeAlias = Literal[     "system-ui",     "transitional",     "old-style",     "humanist",     "geometric-humanist",     "classical-humanist",     "neo-grotesque",     "monospace-slab-serif",     "monospace-code",     "industrial",     "rounded-sans",     "slab-serif",     "antique",     "didone",     "handwritten", ]`

The `stack=` argument of [`opt_table_font()`](GT.opt_table_font.md#great_tables.GT.opt_table_font) takes one, as does
[`system_fonts()`](system_fonts.md#great_tables.system_fonts).
