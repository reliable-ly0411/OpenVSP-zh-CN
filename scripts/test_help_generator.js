// 运行 node scripts/test_help_generator.js，需在 PATH 中提供 Pandoc 3.9。
const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const help = fs.mkdtempSync(path.join(os.tmpdir(), "openvsp-help-test-"));
const output = path.join(help, "html");
const generator = "build_help_zh.js";

function run(...args) {
    const result = spawnSync(process.execPath, [generator, ...args], { cwd: help, encoding: "utf8" });
    if (result.error) throw result.error;
    return result;
}

try {
    // 在隔离目录执行真实 CLI，避免对仓库内的帮助页面写入测试内容。
    fs.mkdirSync(output);
    for (const file of [generator, "links-to-html.lua"]) {
        fs.copyFileSync(path.join(__dirname, "../src/help", file), path.join(help, file));
    }
    const header = "---\nlang: zh-CN\ntitle: 中文帮助\n---\n\n";
    fs.writeFileSync(path.join(help, "index.md"), header + "[详情](Detail.md#design)\n");
    fs.writeFileSync(path.join(help, "Detail.md"),
        (header + "## Design\n\n$x^2$\n\n## Design\n").replaceAll("\n", "\r\n"));
    fs.writeFileSync(path.join(help, "Wing.md"), "---\ntitle: Wing\n---\n\nEnglish: $x^2$\n");
    const upstream = path.join(output, "Wing.html");
    const preserved = Buffer.from("<html>\r\n<math><msup><mi>x</mi><mn>2</mn></msup></math>\r\n</html>");
    fs.writeFileSync(upstream, preserved);

    const detail = path.join(output, "Detail.html");
    const index = path.join(output, "index.html");
    fs.writeFileSync(detail, "stale");
    fs.writeFileSync(index, "stale");
    const stale = run("--check");
    assert.notEqual(stale.status, 0);
    assert.match(stale.stderr, /Regenerate stale help/);
    assert.equal(fs.readFileSync(detail, "utf8"), "stale");
    assert.equal(fs.readFileSync(index, "utf8"), "stale");

    const generated = run();
    assert.equal(generated.status, 0, generated.stderr);
    assert.match(generated.stdout, /Generated 2 localized help pages/);
    const html = fs.readFileSync(detail, "utf8");
    assert.match(html, /lang="zh-CN"/);
    assert.match(html, /href="index.html">目录<\/a>/);
    assert.match(html, /<math /);
    assert.match(html, /id="design"/);
    assert.match(html, /id="design-1"/);
    const contents = fs.readFileSync(index, "utf8");
    assert.match(contents, /href="Detail.html#design"/);
    assert.doesNotMatch(contents, /href="index.html"/);
    const checked = run("--check");
    assert.equal(checked.status, 0, checked.stderr);
    assert.match(checked.stdout, /Checked 2 localized help pages/);
    assert.deepEqual(fs.readFileSync(upstream), preserved);

    // 输出若指向其他页面，拒绝覆盖原版帮助。
    if (process.platform !== "win32") {
        fs.unlinkSync(detail);
        fs.symlinkSync(upstream, detail);
        const linked = run();
        assert.notEqual(linked.status, 0);
        assert.match(linked.stderr, /symbolic link/);
        assert.deepEqual(fs.readFileSync(upstream), preserved);
        fs.unlinkSync(detail);
        const source = path.join(help, "Detail.md");
        fs.unlinkSync(source);
        fs.symlinkSync(path.join(help, "index.md"), source);
        const linkedSource = run();
        assert.notEqual(linkedSource.status, 0);
        assert.match(linkedSource.stderr, /symbolic link/);
        assert.equal(fs.existsSync(detail), false);
    }
    console.log("Help generator CLI tests passed.");
} finally {
    fs.rmSync(help, { recursive: true, force: true });
}
