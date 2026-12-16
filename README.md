# Kiri Gothic Mono

Fork of [Kiri Gothic](https://www.akenotsuki.com/eyeben/fonts/kirigo-en.html) that merges Latin and symbol glyphs from [Iosevka](https://github.com/be5invis/iosevka) to create a fully [duospaced font](https://en.wikipedia.org/wiki/Duospaced_font). With another bunch of manual fixes, this results in [the only font I know of](https://rec98.nmlgc.net/blog/2026-12-31#font-2026-12-31) that is perfectly* metric-compatible with the built-in ROM font of the [NEC PC-98](https://en.wikipedia.org/wiki/PC-98), and the way it was rendered by that architecture's text GDC chip:

* ASCII is halfwidth
* Greek and Cyrillic are fullwidth
* Halfwidth Katakana are covered
* All other glyphs that were part of the PC-98's font ROM are fullwidth
* Kanji coverage includes the [78JIS forms that actually appear in both NEC's and Epson's font ROMs](https://rec98.nmlgc.net/blog/2026-12-31#charref-2026-12-31), at their [respective Unicode codepoints](https://harjit.moe/jismappings.html).
* Width-compressing ligatures were either removed or gated behind opt-in OpenType features.

(* The font still lacks the PC-98's further halfwidth characters without dedicated halfwidth codepoints in Unicode – i.e., the [additional Katakana at the end of 区10, and the GB 2312 box drawing characters in 区11](https://rec98.nmlgc.net/blog/2026-12-31#hw-2026-12-31). Supporting them via [variation selectors](https://harjit.moe/applehints.html) might be worth doing in a future version. Not by me though, I'm done with this.)

For consistency reasons, I removed Kiri Gothic's proportional `ital` and `vrt2` glyphs. Maintaining duospacing required deleting several proportional ligature glyphs, but all of those also had equally proportional `vrt2`, `ital`, and `vrt2`+`ital` variants. Retaining these variants would have required entirely new `GSUB` lookups, which just wasn't worth doing for glyphs that no longer visually and metrically match the rest of the font.\
Besides, how would you even test the result? I don't care about typesetting outside of HTML/CSS/SVG, [`writing-mode: vertical-rl;`](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/writing-mode) doesn't even use `vrt2`, and [the feature was considered deprecated in 2019](https://ccjktype.fonts.adobe.com/2019/07/aj17-gsub-features.html) anyway.\
Kiri Gothic's original 12 `pwid` glyphs are still present though, as they don't interfere with the goals of this fork.

Unicode coverage matches the original Kiri Gothic.

## Preview

The first 16 rows of the PC-98's double-byte character set:

![ExtraLight](preview_0_ExtraLight.svg)

![Light](preview_1_Light.svg)

![Normal](preview_2_Normal.svg)

![Regular](preview_3_Regular.svg)

![Medium](preview_4_Medium.svg)

![Bold](preview_5_Bold.svg)

![Heavy](preview_6_Heavy.svg)

## Building

* `pip install -r requirements.txt`
* [`tup`](https://gittup.org/tup/)

## License

All font data is licensed under the [SIL Open Font License Version 1.1](LICENSE), all [scripts](scripts/) are licensed under the [GNU General Public License Version 3](scripts/LICENSE).
