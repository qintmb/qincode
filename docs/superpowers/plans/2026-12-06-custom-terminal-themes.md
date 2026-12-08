# Empat Tema Terminal Custom Qincode Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Menambahkan empat tema terminal sumber Herdr ke Qincode v0.30.2 dan memasangnya sebagai binary personal.

**Architecture:** Tambahkan enum `Theme`, palet UI, theme syntect khusus, serta registrasi key. Semua mapping warna berasal langsung dari empat file Ghostty sumber.

**Tech Stack:** Rust, ratatui, syntect, serde, TOML, Cargo.

**Spec:** `docs/superpowers/specs/2026-12-06-custom-terminal-themes-design.md`

## Global Constraints

- Versi sumber: `v0.30.2`.
- Key: `ayu-dark`, `catppuccin-mocha`, `dracula-default`, `tokyo-night-default`.
- Binary personal: `~/.local/bin/qincode`.
- Tanpa dependency baru.
- Semua warna sourced dari file Ghostty lokal.

## Review Focus

- Key tema harus round-trip melalui `settings.toml`.
- Empat tema harus muncul pada picker.
- Syntax theme harus tersedia dan memakai background sumber.
- Warna role harus menjaga kontras dan status tetap berbeda.

---

### Task 1: UI Palet Empat Tema

**Files:**
- Modify: `src/theme.rs`
- Test: `src/theme.rs`

**Interfaces:**
- Consumes: `Palette`, `Theme`, `Theme::ALL`, `Theme::name`, `Theme::palette`, `Theme::syntax_theme`.
- Produces: empat enum tema dan key serialisasinya.

- [x] **Step 1: Tulis test gagal** untuk empat key, nama picker, warna background/foreground/accent sumber.
- [x] **Step 2: Jalankan `cargo test --locked theme::tests`**, konfirmasi gagal karena enum belum ada.
- [x] **Step 3: Implementasikan enum, konstanta `Palette`, `ALL`, `name`, `syntax_theme`, `palette`.**
- [x] **Step 4: Jalankan test tema**, konfirmasi lulus.

### Task 2: Syntax Highlighting Empat Tema

**Files:**
- Modify: `src/highlight.rs`
- Test: `src/highlight.rs`

**Interfaces:**
- Consumes: palet `Theme` empat tema.
- Produces: theme syntect named `Ayu Dark`, `Catppuccin Mocha`, `Dracula Default`, `Tokyo Night Default`.

- [x] **Step 1: Tulis test gagal** untuk keberadaan empat syntax theme dan background sumber.
- [x] **Step 2: Jalankan test**, konfirmasi gagal.
- [x] **Step 3: Implementasikan builder syntax theme generik dari palet UI.**
- [x] **Step 4: Jalankan test syntax**, konfirmasi lulus.

### Task 3: Build, Validasi, Instalasi

**Files:**
- Modify: `docs/superpowers/plans/2026-12-06-custom-terminal-themes.md` untuk checklist.

**Interfaces:**
- Consumes: source Qincode custom.
- Produces: `~/.local/bin/qincode`.

- [x] **Step 1: Jalankan `cargo fmt --check` dan `cargo test --locked`.**
- [x] **Step 2: Jalankan `cargo build --release --locked`.**
- [x] **Step 3: Hitung kontras WCAG dan smoke test setting keempat key.**
- [x] **Step 4: Install `target/release/qincode` ke `~/.local/bin/qincode`, lalu jalankan `type -a qincode` dan `qincode --version`.**
