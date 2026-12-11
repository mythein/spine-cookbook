"""Two things MkDocs does not do by itself for this site.

1. A line `{{ example: examples/<file> }}` in a page becomes that file as a code block, so the
   examples page shows the files of the repository and cannot drift from them.
2. Every page's Markdown is written beside its HTML (`<page>/index.md`), which is what the
   "Copy as Markdown" and "View as Markdown" buttons read.
"""

import os
import re

EXAMPLE = re.compile(r"^\{\{ example: (examples/[A-Za-z0-9_.-]+) \}\}$", re.M)
LANGUAGES = {".py": "python", ".sh": "sh", ".json": "json", ".yaml": "yaml", ".yml": "yaml"}
_sources = {}


def _example(match, root):
    path = match.group(1)
    with open(os.path.join(root, path), encoding="utf-8") as f:
        code = f.read().rstrip("\n")
    language = LANGUAGES.get(os.path.splitext(path)[1], "text")
    return f'```{language} title="{path}"\n{code}\n```'


def on_page_markdown(markdown, page, config, files):
    root = os.path.dirname(config["config_file_path"])
    markdown = EXAMPLE.sub(lambda match: _example(match, root), markdown)
    _sources[page.file.dest_uri] = markdown
    return markdown


def on_post_build(config):
    for dest, markdown in _sources.items():
        target = os.path.join(config["site_dir"], os.path.splitext(dest)[0] + ".md")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(markdown if markdown.endswith("\n") else markdown + "\n")
    _sources.clear()
