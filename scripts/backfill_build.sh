#!/usr/bin/env bash
set -euo pipefail
ROOT="$GITHUB_WORKSPACE"
SOURCE="$ROOT/source"
TOOLS="$ROOT/tooling/scripts"
cd "$SOURCE"
test "$(uname -m)" = "$BACKFILL_ARCH"
if [[ $(uname) == Darwin ]]; then
  if [[ ${NATIVE_RELEASE:-false} == true ]]; then
    python "$TOOLS/native_macos_toolchain.py" preflight --report "$ROOT/macos-toolchain.json"
  fi
  brew install swig libomp doxygen graphviz pandoc zstd
  if [[ ${NATIVE_RELEASE:-false} == true ]]; then
    brew install "llvm@$BACKFILL_LLVM" --force-bottle --ignore-dependencies
    python "$TOOLS/native_macos_toolchain.py" verify --report "$ROOT/macos-toolchain.json"
  else
    brew install "llvm@$BACKFILL_LLVM" --ignore-dependencies
  fi
  export CC="$(brew --prefix "llvm@$BACKFILL_LLVM")/bin/clang"
  export CXX="$(brew --prefix "llvm@$BACKFILL_LLVM")/bin/clang++"
  python -m venv "$ROOT/venv"
else
  sudo apt-get update
  sudo apt-get install --yes build-essential gcc-13 g++-13 git zip unzip \
    python3-dev python3-venv libxml2-dev libjpeg-dev libglm-dev fonts-noto-cjk \
    xvfb xauth libglew-dev libglu1-mesa-dev libfltk1.3-dev fluid xorg-dev swig doxygen graphviz pandoc
  export CC=gcc-13 CXX=g++-13
  python3 -m venv "$ROOT/venv"
fi
source "$ROOT/venv/bin/activate"
numpy_spec=numpy==1.26.4
if [[ -n ${OPENVSP_NATIVE_SOURCE_PROFILE:-} ]]; then
  test -z "${OPENVSP_QA_PARITY_PROFILE+x}"
  python "$TOOLS/native_356_contract.py" "$SOURCE"
  test "$(git rev-parse HEAD)" = "$BACKFILL_SHA"
  numpy_spec=numpy
elif [[ -n "${OPENVSP_QA_PARITY_PROFILE+x}" ]]; then
  test "$OPENVSP_QA_PARITY_PROFILE" = ubuntu-24.04-amd64-upstream-3.56.0
  test "$BACKFILL_PLATFORM" = Ubuntu-24.04_amd64
  test "$BACKFILL_ARCH" = x86_64
  test "$BACKFILL_VERSION" = 3.56.0
  test "$BACKFILL_SHA" = abd763fe3dfce1b5fd43dd09ae5bb31d4ea19930
  test "$(git rev-parse HEAD)" = "$BACKFILL_SHA"
  . /etc/os-release
  test "$ID" = ubuntu
  test "$VERSION_ID" = 24.04
  # The official 3.56 workflow resolves unpinned NumPy for native compilation.
  numpy_spec=numpy
fi
python -m pip install 'cmake==3.31.6' "$numpy_spec" 'setuptools<76' wheel
if [[ -n "${OPENVSP_QA_PARITY_PROFILE+x}" || -n ${OPENVSP_NATIVE_SOURCE_PROFILE:-} ]]; then
  export OPENVSP_QA_NUMPY_BUILD_VERSION="$(python -c 'import numpy; print(numpy.__version__)')"
  printf 'OpenVSP parity build NumPy: %s\n' "$OPENVSP_QA_NUMPY_BUILD_VERSION"
fi
python -c 'import os,sys; assert ".".join(map(str,sys.version_info[:2])) == os.environ["BACKFILL_PYTHON"]'
# ExternalProject children inherit these flags. Do not claim a lower macOS deployment target.
export CFLAGS="-O2 -fPIC -ffile-prefix-map=$ROOT=/usr/src/openvsp -fdebug-prefix-map=$ROOT=/usr/src/openvsp"
export CXXFLAGS="$CFLAGS"
libargs=()
args=()
if [[ $(uname) == Darwin ]]; then
  libargs+=("-DCMAKE_OSX_ARCHITECTURES=$BACKFILL_ARCH")
  args+=("-DCMAKE_OSX_ARCHITECTURES=$BACKFILL_ARCH" "-DOpenMP_ROOT=$(brew --prefix libomp)" -DCMAKE_INSTALL_RPATH_USE_LINK_PATH=ON)
  if [[ -n ${OPENVSP_NATIVE_SOURCE_PROFILE:-} && "$BACKFILL_ARCH" == x86_64 ]]; then
    # Match the official 3.56 Intel workaround: avoid LLVM16's accidental dylib.
    args+=("-DOpenMP_omp_LIBRARY=$(brew --prefix libomp)/lib/libomp.a")
  fi
  export LDFLAGS='-Wl,-headerpad_max_install_names'
  if grep -q 'CMAKE_ARGS' Libraries/cmake/External_LibXml2.cmake; then
    export CMAKE_TOOLCHAIN_FILE="$TOOLS/backfill_libxml_toolchain.cmake"
    export BACKFILL_LIBXML_SYSCONFDIR=/etc
  else
    # 3.51.x uses historical autotools; do not assume CMake settings affect it.
    export BACKFILL_LIBXML_SYSCONFDIR=historical-autotools-default
  fi
else
  args+=(-DCMAKE_INSTALL_RPATH_USE_LINK_PATH=OFF '-DCMAKE_INSTALL_RPATH=$ORIGIN/lib')
  libargs+=(-DVSP_USE_SYSTEM_LIBXML2=ON -DVSP_USE_SYSTEM_GLM=ON -DVSP_USE_SYSTEM_GLEW=ON)
fi
if [[ -f scripts/localization_tests/CMakeLists.txt ]]; then
  cmake -S scripts/localization_tests -B "$ROOT/localization-tests"
  cmake --build "$ROOT/localization-tests" --parallel 2
  ctest --test-dir "$ROOT/localization-tests" --output-on-failure
else
  echo 'Historical source has no C++ localization test target; independent package/model tests remain mandatory.'
fi
cmake -S Libraries -B buildlibs -DCMAKE_BUILD_TYPE=Release "${libargs[@]}"
cmake --build buildlibs --parallel 2
if [[ ${BACKFILL_LIBXML_SYSCONFDIR:-} == /etc ]]; then
  # Fail if a child ignored the scoped toolchain setting; never patch binary bytes.
  grep -Fx '#define XML_SYSCONFDIR "/etc"' buildlibs/LIBXML2-prefix/src/LIBXML2-build/config.h
fi
configure_source() {
  cmake -S src -B build -DCMAKE_BUILD_TYPE=Release -DVSP_CPACK_GEN=ZIP -DVSP_NO_PYDOC=ON -DPANDOC_EXECUTABLE=/nonexistent/pandoc \
  -DCMAKE_POSITION_INDEPENDENT_CODE=ON -DCMAKE_INSTALL_PREFIX=/opt/OpenVSP \
  "-DVSP_LIBRARY_PATH=$SOURCE/buildlibs" "-DPython3_EXECUTABLE=$(command -v python)" \
  "-DPYTHON_EXECUTABLE=$(command -v python)" "${args[@]}"
}
if [[ -n "${OPENVSP_QA_PARITY_PROFILE+x}" || -n ${OPENVSP_NATIVE_SOURCE_PROFILE:-} ]]; then
  configure_source | tee "$ROOT/rc18-source-configure.log"
  grep -Fx -- "--   Numpy version: $OPENVSP_QA_NUMPY_BUILD_VERSION" "$ROOT/rc18-source-configure.log"
else
  configure_source
fi
cmake --build build --target package --parallel 2
# Build options must not rewrite the immutable historical source.
git diff --quiet --exit-code
git diff --cached --quiet --exit-code
python "$TOOLS/check_source_worktree.py" "$SOURCE"
# Historical sources lack a common archive checker; verify the final relocated ZIP below.
package=$(find build -maxdepth 1 -type f -name 'OpenVSP-*.zip')
test "$(printf '%s\n' "$package" | wc -l | tr -d ' ')" = 1
unzip -t "$package"
mkdir "$ROOT/stage"
unzip -q "$package" -d "$ROOT/stage"
# 3.51.2 did not install AGENTS.md. Supplement it from that same immutable source.
package_root=$(find "$ROOT/stage" -mindepth 1 -maxdepth 1 -type d)
test -n "$package_root"
if [[ ! -f "$package_root/AGENTS.md" ]]; then
  git show HEAD:AGENTS.md > "$package_root/AGENTS.md"
fi
if [[ ${NATIVE_RELEASE:-false} == true ]]; then
  python "$TOOLS/native_verify.py" "$ROOT/stage" "$SOURCE" "$ROOT/deliverables"
  if [[ $(uname) == Darwin ]]; then
    cp "$ROOT/macos-toolchain.json" "$ROOT/deliverables/toolchain.json"
  fi
else
  python "$TOOLS/backfill_verify.py" "$ROOT/stage" "$SOURCE" "$ROOT/deliverables"
fi
