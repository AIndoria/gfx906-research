# gfx906 Research licensing and attribution

Copyright (c) 2026 Abhishek "Abe" Indoria

This notice covers original work in gfx906 Research owned by Abhishek "Abe" Indoria of Indoria Labs. Other authors retain their rights.

You may redistribute and modify the software covered by the [GNU General Public License, version 3 only](LICENSE) under its terms. It comes without any warranty, including the implied warranties of merchantability and fitness for a particular purpose. The table below identifies the applicable terms for each component.

| Material | Terms |
|---|---|
| Original software, including `tools/*.py`, experiment replay programs and prompt generators | [GPL-3.0-only](LICENSE) |
| Ruby contribution series under `patches/ruby/`, including the patches and their manifests | [MIT](patches/ruby/LICENSE). Preserve the upstream notice for G0ldd1 and the applicable contributor notices. |
| Original writing, including experiment reports, articles, lessons and diagrams | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Original measurements, including the values recorded in CSV, JSON, benchmark output and GFX-006’s `scans.txt` | [CC0 1.0](LICENSES/CC0-1.0.txt) to the extent we hold rights in them |
| Third-party code, quotations, software output and external datasets | Their original terms. The CC0 dedication covers only our measurements. |

For example, you can reuse the recorded timings in [GFX-006](experiments/GFX-006/) under CC0. The report is CC BY 4.0 and its Python replay program is GPL-3.0-only. Follow the license of the exact source revision linked by the report for the GPU implementation.

Keep the license and attribution of any code you import. Research code derived from AGPL-only ruby-indoria components must carry AGPL-3.0-only where those terms apply. Identify such code and include the applicable license with it. The MIT contribution archive remains independently usable under MIT. See the [ruby-indoria component terms](https://github.com/AIndoria/ruby-indoria/blob/main/NOTICE.md).

## Attribution

For original publications, credit Abhishek "Abe" Indoria at Indoria Labs, link the source and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and indicate any changes. The [citation example](CREDITS.md#citing-an-experiment) shows how to identify a particular result. Citations for CC0 measurements are welcome and optional.

## Contributions

Contributors retain copyright in their original work. By submitting material you agree to the applicable terms above and confirm you have authority to do so. Identify third-party material and retain its notices. Offer upstream Ruby patches under MIT and keep them separate from copyleft-only dependencies. No separate contributor agreement is required.
