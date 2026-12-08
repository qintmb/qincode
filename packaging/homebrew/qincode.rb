class Qincode < Formula
  desc "Terminal IDE with file-tree sidebar, embedded terminals and syntax highlighting"
  homepage "https://github.com/qintmb/qincode"
  # Both values are printed in the release workflow's run summary ("Homebrew source
  # checksum"), so bumping a version is a copy/paste.
  #
  # Whatever you take the checksum from, check it is an archive first. A `curl | shasum` while
  # GitHub was returning 429 once put the hash of a 199-byte error page in here, and a formula
  # with the wrong checksum does not fail loudly — it downloads, mismatches, and looks like a
  # hung install.
  url "https://github.com/qintmb/qincode/archive/refs/tags/v0.30.2.tar.gz"
  sha256 "f4aa5c3722975ce59118a74df363a8c9f439ab20f04f1f2e63a80b9e99e76fe7"
  license "MIT"
  head "https://github.com/qintmb/qincode.git", branch: "main"
  depends_on "rust" => :build
  # Homebrew on Linux builds this from source too, and the clipboard integration (arboard)
  # needs libxcb there — on macOS the system frameworks cover it.
  on_linux do
    depends_on "pkgconf" => :build
    depends_on "libxcb"
  end
  def install
    # Builds the [[bin]] named `qincode` (the crate itself is `qincode`).
    system "cargo", "install", *std_cargo_args
    # Keep the bundled Nerd Font with the install, so it stays available even if the
    # source tree is gone.
    pkgshare.install "assets/fonts"
    man1.install "docs/qincode.1"
  end
  def caveats
    <<~EOS
      The file-tree icons need a Nerd Font. To install the bundled one for your user:
        qincode --install-font
      A copy also lives at:
        #{opt_pkgshare}/fonts
      On macOS, to give Qincode an icon in the Dock and let Finder open
      files with it (needs Ghostty, and builds the bundle locally so it
      arrives without Gatekeeper's quarantine):
        qincode --install-app
      Previews are optional extras, not requirements — without them Qincode
      simply shows less, rather than failing:
        brew install poppler     PDF pages (ghostscript also works)
        brew install pandoc typst  Markdown as a real document, pictures and all
        brew install chafa       pictures inside a terminal pane
      The numeric workspaces (qincode -w octave, qincode -w pylab) drive the
      interpreter you already have, and nothing is installed into it.
      Nothing here is bundled either:
        brew install octave      an Octave session to run cells in
        brew install gnuplot     plots from an Octave session with no display
                                 (a remote server over ssh) — it needs no X
        pip install matplotlib   plots from a Python session — it has to be
                                 the same python your terminal runs
      Settings live in ~/.config/cleecode/settings.toml.
    EOS
  end
  test do
    assert_match version.to_s, shell_output("#{bin}/qincode --version")
    assert_match "USAGE", shell_output("#{bin}/qincode --help")
  end
end
