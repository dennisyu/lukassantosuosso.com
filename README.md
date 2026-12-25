# lukassantosuosso.com

Lukas Santosuosso's personal site. Plain HTML on GitHub Pages: merging to `main` publishes it.

## Before you change anything

1. **Start from the current `main`.** On December 14 a redesign was built from an older copy and put back two dead links that had been fixed five hours earlier.
2. **Keep every picture in `assets/`.** Never point an `<img>` at a Google Drive or Photos address (`lh3.googleusercontent.com/drive-storage/...`). Those addresses expire. All 101 gallery photos went blank that way.
3. **Run the check** before you publish, and again on the live site afterward:

   ```
   python3 tools/check_site.py
   python3 tools/check_site.py --live
   ```

4. **Do not change the "look for my brother Nick's name" wording** by the PayPal code, on either page. Dennis is holding it (December 21).
5. Facts about Isabella come from the family's own public words. Do not add medical details or a new dollar figure.

## Photos

- `assets/gallery/NAME.webp` is the full view (1280 px long side) and `NAME-560.webp` is the one on the page.
- Every photo needs a specific caption and alt text that match what is in the picture. Lukas is the shorter brother with the Olympus camera; Nick is taller with curly hair.
- Export with no metadata, so no location data is published.
- December 9 crater photos are the Santa Ana volcano (Ilamatepec). December 11 surf photos are El Zonte.
