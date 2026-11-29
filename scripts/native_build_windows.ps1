$ErrorActionPreference = 'Stop'
# A neutral drive alias keeps MSVC __FILE__ paths independent of the runner's
# private workspace. This does not alter sources or rewrite compiled bytes.
if (Test-Path O:\) { throw 'Neutral O: build drive is already occupied' }
subst O: $env:GITHUB_WORKSPACE
if ($LASTEXITCODE -ne 0) { throw 'Could not create neutral build drive' }
try {
    $root = 'O:\'
    Set-Location O:\source
    # Use the reviewed, bundled HTML help; Pandoc regeneration is disabled below.
    choco install --yes swig
    if ($LASTEXITCODE -ne 0) { throw 'Build dependency installation failed' }
    python -m venv O:\venv
    if ($LASTEXITCODE -ne 0) { throw 'Build venv creation failed' }
    $env:PATH = "O:\venv\Scripts;$env:PATH"
    $numpySpec = 'numpy==1.26.4'
    if ($env:OPENVSP_NATIVE_SOURCE_PROFILE) {
        if (Test-Path Env:OPENVSP_QA_PARITY_PROFILE) { throw 'Native and legacy QA profiles are mutually exclusive' }
        python -X utf8 O:\tooling\scripts\native_356_contract.py O:\source
        if ($LASTEXITCODE -ne 0) { throw 'Native source/platform contract failed' }
        if ((git rev-parse HEAD) -ne $env:BACKFILL_SHA) { throw 'Wrong sealed product source' }
        $numpySpec = 'numpy'
    }
    python -m pip install 'cmake==3.31.6' $numpySpec 'setuptools<76' wheel 'pefile==2024.8.26'
    if ($LASTEXITCODE -ne 0) { throw 'Build Python dependencies failed' }
    if ($env:OPENVSP_NATIVE_SOURCE_PROFILE) {
        $env:OPENVSP_QA_NUMPY_BUILD_VERSION = (python -c 'import numpy; print(numpy.__version__)')
        if ($LASTEXITCODE -ne 0) { throw 'Build NumPy version query failed' }
    }
    python -c 'import os,sys; assert ".".join(map(str,sys.version_info[:2])) == os.environ["BACKFILL_PYTHON"]'
    if ($LASTEXITCODE -ne 0) { throw 'Wrong Python ABI selected' }
    cmake -S scripts/localization_tests -B O:\localization-tests
    if ($LASTEXITCODE -ne 0) { throw 'Localization test configure failed' }
    cmake --build O:\localization-tests --config Release --parallel 2
    if ($LASTEXITCODE -ne 0) { throw 'Localization test build failed' }
    ctest --test-dir O:\localization-tests -C Release --output-on-failure
    if ($LASTEXITCODE -ne 0) { throw 'Localization regressions failed' }
    if ($env:OPENVSP_NATIVE_SOURCE_PROFILE) {
        # Compile only the exact product helper/functions first. This is not an
        # approximate reimplementation and cannot substitute for package gates.
        cmake -S O:\tooling\scripts\unicode_path_tests -B O:\unicode-path-build -A x64 `
            -DUNICODE_SOURCE_ROOT=O:/source -DPATTERN_BASELINE=ca4958f2cf98d5e787a2a3fa37efb497e4903902
        if ($LASTEXITCODE -ne 0) { throw 'Exact product CRT probe configure failed' }
        cmake --build O:\unicode-path-build --config Release --parallel 2
        if ($LASTEXITCODE -ne 0) { throw 'Exact product CRT probe build failed' }
        python -X utf8 O:\tooling\scripts\native_windows_unicode.py crt `
            --executable O:\unicode-path-build\Release\unicode_path_probe.exe --output O:\unicode-evidence\crt.json
        if ($LASTEXITCODE -ne 0) { throw 'Exact Windows CRT path regression failed' }
        python -X utf8 O:\tooling\scripts\native_windows_unicode.py patterns `
            --executable O:\unicode-path-build\Release\unicode_pattern_probe.exe `
            --source-baseline ca4958f2cf98d5e787a2a3fa37efb497e4903902 --output O:\unicode-evidence\patterns.json
        if ($LASTEXITCODE -ne 0) { throw 'Exact Windows directory-pattern regression failed' }
    }
    cmake -S Libraries -B buildlibs -A x64 -DCMAKE_BUILD_TYPE=Release
    if ($LASTEXITCODE -ne 0) { throw 'Dependency configure failed' }
    cmake --build buildlibs --config Release --parallel 2
    if ($LASTEXITCODE -ne 0) { throw 'Dependency build failed' }
    cmake -S src -B build -A x64 -DCMAKE_BUILD_TYPE=Release -DVSP_CPACK_GEN=ZIP -DVSP_NO_PYDOC=ON `
        -DPANDOC_EXECUTABLE=O:/unavailable/pandoc -DVSP_LIBRARY_PATH=O:/source/buildlibs `
        -DPython3_EXECUTABLE=O:/venv/Scripts/python.exe -DPYTHON_EXECUTABLE=O:/venv/Scripts/python.exe 2>&1 | Tee-Object -FilePath O:\source-configure.log
    if ($LASTEXITCODE -ne 0) { throw 'OpenVSP configure failed' }
    if ($env:OPENVSP_NATIVE_SOURCE_PROFILE) {
        $expectedNumpy = "--   Numpy version: $env:OPENVSP_QA_NUMPY_BUILD_VERSION"
        if (-not (Get-Content O:\source-configure.log).Contains($expectedNumpy)) { throw 'CMake used a different NumPy build ABI' }
    }
    cmake --build build --target package --config Release --parallel 2
    if ($LASTEXITCODE -ne 0) { throw 'OpenVSP package build failed' }
    git diff --quiet --exit-code
    if ($LASTEXITCODE -ne 0) { throw 'Build modified tracked source' }
    git diff --cached --quiet --exit-code
    if ($LASTEXITCODE -ne 0) { throw 'Build modified index' }
    $packages = @(Get-ChildItem build -Filter 'OpenVSP-*.zip')
    if ($packages.Count -ne 1) { throw 'Expected one CPack ZIP' }
    Expand-Archive -LiteralPath $packages[0].FullName -DestinationPath O:\stage
    python -X utf8 O:\tooling\scripts\native_verify.py O:\stage O:\source O:\deliverables
    if ($LASTEXITCODE -ne 0) { throw 'Native package verification failed' }
} finally {
    Set-Location $env:GITHUB_WORKSPACE
    subst O: /D
}
