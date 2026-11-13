# Maintainer: Arnob90 <arnob8066@gmail.com>
pkgname=sub-extractor
pkgver=0.1.0
pkgrel=1
pkgdesc="Download YouTube subtitles (json3) and print them as plaintext."
arch=("any")
url="https://github.com/Arnob90/youtube-subtitle-extractor"
license=("MIT")
depends=("python" "python-yt-dlp")
makedepends=("python-uv_build" "python-wheel")
checkdepends=()
optdepends=()
provides=("${pkgname}")
conflicts=()
replaces=()
source=("git+https://github.com/Arnob90/youtube-subtitle-extractor.git#tag=v${pkgver}")
sha256sums=("SKIP")

package() {
  cd "${srcdir}/${pkgname}"
  python -m pip install --no-deps --root="${pkgdir}" --ignore-installed .
}