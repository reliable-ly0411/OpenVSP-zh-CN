// 用 Pandoc 3.9 生成中文帮助。例：node build_help_zh.js --check 仅检查是否需要重新生成。
const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");

const check = process.argv[2] === "--check";
if (process.argv.length > (check ? 3 : 2)) {
    throw new Error("Usage: node build_help_zh.js [--check]");
}

let count = 0;
for (const name of fs.readdirSync(__dirname).filter(name => name.endsWith(".md"))) {
    // 仅处理标注中文的页面，未翻译的 HTML 沿用上游版本。
    const input = path.join(__dirname, name);
    const output = path.join(__dirname, "html", path.basename(name, ".md") + ".html");
    // 帮助文件应独立存放，避免通过符号链接误写其他页面。
    if (fs.lstatSync(input).isSymbolicLink() || fs.lstatSync(output, { throwIfNoEntry: false })?.isSymbolicLink()) {
        throw new Error("Unexpected help symbolic link: " + name);
    }
    const source = fs.readFileSync(input, "utf8");
    if (!/^---\r?\nlang: zh-CN\r?\n/.test(source)) {
        continue;
    }
    const html = execFileSync("pandoc", [
        name, "--standalone", "--mathml", "--from=gfm+tex_math_gfm+yaml_metadata_block",
        "--to=html5", "--css=github-pandoc.css", "--lua-filter=links-to-html.lua",
    ], { cwd: __dirname, encoding: "utf8" });
    if (check) {
        if (fs.readFileSync(output, "utf8") !== html) {
            throw new Error("Regenerate stale help: " + name);
        }
    } else {
        fs.writeFileSync(output, html);
    }
    count++;
}
console.log(`${check ? "Checked" : "Generated"} ${count} localized help pages.`);
