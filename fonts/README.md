# Fonts

Download these free (SIL Open Font License) fonts from Google Fonts and drop the .ttf files in this folder (they are git-ignored):

| Style | Font | File names the default config expects |
|---|---|---|
| A Premium Gold | Inter Tight | `InterTight-VariableFont_wght.ttf` |
| B Clean Minimal | Plus Jakarta Sans | `PlusJakartaSans-VariableFont_wght.ttf` |
| C Bold Energetic | Anton | `Anton-Regular.ttf` |

For the 30-second reel renderer (libass, matched by font family name) also install static copies or install the fonts system-wide. Family names used in the ASS files come from `brand-config.json → styles.X.ass_font`; change both the file names (`fonts`) and the names (`styles`) to use your own brand fonts.
