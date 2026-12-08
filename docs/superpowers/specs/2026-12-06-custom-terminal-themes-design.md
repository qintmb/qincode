# Empat Tema Terminal Custom Qincode

## Tujuan

Tambahkan `ayu-dark`, `catppuccin-mocha`, `dracula-default`, dan `tokyo-night-default` ke picker tema Qincode v0.30.2, lalu pasang binary personal ke `~/.local/bin/qincode` tanpa mengganti Homebrew.

## Sumber

Palet diambil dari `~/.config/herdr/plugins/github/herdr-theme-picker-1436a6565ad2/themes/<slug>`. Sumber berlisensi MIT. Nama palet asli dipertahankan; lisensi tiap skema sumber tetap milik;format Ghostty hanya memuat warna ANSI.

## Pendekatan

Tema menjadi enum bawaan baru, bukan loader runtime. Ini perubahan terkecil yang tetap memberi key `settings.toml`, picker, serialisasi, syntax highlighting, dan icon launcher.

Mapping UI mengikuti 16 warna ANSI:

- `background`, `foreground`, `selection-background` langsung dipakai.
- `accent` memakai palette 4; status memakai palette 1/2/3.
- Surface berasal dari background/palette 0; teks redup dari palette 8.
- `handle_stripes` memakai enam warna aksen unik.

Syntax highlighting memakai palet 16 warna yang sama lewat theme syntect khusus, sehingga UI dan kode berasal dari sumber yang sama.

## Validasi

- TDD untuk key, registrasi picker, dan warna sumber.
- Test full `cargo test --locked`.
- Release build `cargo build --release --locked`.
- Cek kontras WCAG AA untuk foreground/background, foreground/selection, on_accent/accent.
- Smoke test binary custom dan setting keempat key.

## Batasan

- Empat tema masih bawaan binary custom; loader file runtime tidak dibuat.
- `brew upgrade qincode` tidak mengubah `~/.local/bin/qincode`.
- Dock launcher bawaan masih menunjuk binary Homebrew; terminal memakai binary custom melalui PATH.
