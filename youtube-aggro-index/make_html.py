"""실행이 끝난 tutorial.ipynb를 GitHub Pages용 웹페이지(index.html)로 바꾼다.

사용법:  python make_html.py                     → index.html
         python make_html.py 입력.ipynb 출력.html

nbconvert의 기본 HTML에 읽기 좋은 글꼴, 목차 사이드바, 읽은 정도 표시줄을 더한다.
그림(figures/*.png)은 HTML 안에 넣어서 파일 하나로 열리게 한다."""
import os
import sys

import nbformat
from nbconvert import HTMLExporter
from traitlets.config import Config

SRC = sys.argv[1] if len(sys.argv) > 1 else "tutorial.ipynb"
OUT = sys.argv[2] if len(sys.argv) > 2 else "index.html"
TITLE = "유튜브 제목 어그로 지수: 어그로 제목은 정말 통할까?"

HEAD = """
<meta name="description" content="한국 유튜브 영상 16,391개로 어그로 제목과 조회수의 관계를 분석한 데이터 사이언스 튜토리얼">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<style>
  :root { --accent: #d62728; --ink: #1f2328; --muted: #59636e; --line: #e3e6ea; --soft: #f6f8fa; }
  html { scroll-behavior: smooth; }
  body.jp-Notebook { background: #fff; color: var(--ink);
    font-family: "Pretendard", -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif; }
  body.jp-Notebook main { max-width: 900px; margin: 0 auto; padding: 36px 20px 140px; }
  @media (min-width: 1280px) { body.jp-Notebook main { margin-left: max(300px, calc(50vw - 450px)); } }
  .jp-RenderedHTMLCommon { font-family: inherit; font-size: 16.5px; line-height: 1.8; color: var(--ink); }
  .jp-RenderedHTMLCommon h1 { font-size: 2.1em; line-height: 1.3; letter-spacing: -0.02em; margin-top: 0.3em; }
  .jp-RenderedHTMLCommon h2 { font-size: 1.55em; letter-spacing: -0.01em; margin-top: 2.4em; padding-top: 0.7em;
    border-top: 1px solid var(--line); }
  .jp-RenderedHTMLCommon h3 { font-size: 1.22em; margin-top: 1.8em; }
  .jp-RenderedHTMLCommon blockquote { border-left: 4px solid var(--accent); background: #fff6f6; color: var(--ink);
    padding: 0.7em 1.1em; margin: 1.2em 0; border-radius: 0 8px 8px 0; }
  .jp-RenderedHTMLCommon table { font-size: 14.5px; border-collapse: collapse; }
  .jp-RenderedHTMLCommon th { background: var(--soft); }
  .jp-RenderedHTMLCommon details { background: var(--soft); border: 1px solid var(--line); border-radius: 10px;
    padding: 0.6em 1.1em; margin: 1.2em 0; }
  .jp-RenderedHTMLCommon details summary { cursor: pointer; }
  .jp-RenderedHTMLCommon img, .jp-RenderedImage img { max-width: 100%; height: auto; }
  .jp-RenderedHTMLCommon a { color: #0b62c4; }
  .jp-InputArea-editor { background: var(--soft) !important; border: 1px solid var(--line) !important; border-radius: 8px; }
  .jp-OutputArea-output { overflow-x: auto; }
  .jp-OutputArea-output pre { font-size: 12.5px; }
  .jp-Cell { padding-left: 0; padding-right: 0; }
  .anchor-link { display: none; }
  #toc { display: none; }
  @media (min-width: 1280px) {
    #toc { display: block; position: fixed; top: 30px; left: max(16px, calc(50vw - 730px)); width: 250px;
      max-height: calc(100vh - 60px); overflow-y: auto; font-size: 13.5px; line-height: 1.45; padding-right: 8px; }
  }
  #toc .toc-title { font-weight: 700; color: var(--muted); font-size: 12px; letter-spacing: 0.08em; margin-bottom: 8px; }
  #toc a { display: block; color: var(--muted); text-decoration: none; padding: 3px 0 3px 10px; border-left: 2px solid var(--line); }
  #toc a.h3 { padding-left: 22px; font-size: 12.5px; }
  #toc a.active { color: var(--accent); border-left-color: var(--accent); font-weight: 600; }
  #progress { position: fixed; top: 0; left: 0; height: 3px; width: 0; background: var(--accent); z-index: 100; }
  .jp-RenderedHTMLCommon table { display: block; overflow-x: auto; max-width: 100%; }
  @media (max-width: 700px) {
    body.jp-Notebook main { padding: 20px 14px 100px; }
    .jp-RenderedHTMLCommon { font-size: 15.5px; }
    .jp-RenderedHTMLCommon h1 { font-size: 1.65em; }
    .jp-RenderedHTMLCommon h2 { font-size: 1.35em; }
    .jp-RenderedHTMLCommon table { font-size: 13px; }
    .jp-InputArea-editor .highlight pre, .jp-InputArea-editor pre { font-size: 11.5px; }
    .jp-OutputArea-output pre { font-size: 11px; }
  }
</style>
"""

BODY_END = """
<div id="progress"></div>
<nav id="toc" aria-label="목차"><div class="toc-title">목차</div></nav>
<script>
(function () {
  const toc = document.getElementById("toc");
  const bar = document.getElementById("progress");
  const heads = [...document.querySelectorAll(".jp-RenderedMarkdown h2, .jp-RenderedMarkdown h3")];
  const links = heads.map(h => {
    const a = document.createElement("a");
    a.textContent = h.textContent.replace("¶", "").trim();
    a.href = "#" + h.id;
    a.className = h.tagName.toLowerCase();
    a.addEventListener("click", e => { e.preventDefault(); h.scrollIntoView({ behavior: "smooth" }); });
    toc.appendChild(a);
    return a;
  });
  function update() {
    let current = 0;
    heads.forEach((h, i) => { if (h.getBoundingClientRect().top < 140) current = i; });
    links.forEach((a, i) => a.classList.toggle("active", i === current));
    const max = document.documentElement.scrollHeight - innerHeight;
    bar.style.width = (max > 0 ? (100 * scrollY) / max : 0) + "%";
  }
  addEventListener("scroll", update, { passive: true });
  update();
})();
</script>
"""

nb = nbformat.read(SRC, as_version=4)
nb.metadata["title"] = TITLE
config = Config()
config.TagRemovePreprocessor.enabled = True
config.TagRemovePreprocessor.remove_input_tags = {"hide-input"}   # 'hide-input' 태그 셀은 코드를 숨기고 결과만
exporter = HTMLExporter(config=config, template_name="lab", embed_images=True,
                        exclude_input_prompt=True, exclude_output_prompt=True)
html, _ = exporter.from_notebook_node(
    nb, resources={"metadata": {"path": os.path.dirname(os.path.abspath(SRC))}})
html = html.replace("-&gt;", "-&#8288;&gt;")   # 글의 '->'가 줄 끝에서 '-'와 '>'로 갈라지지 않게 (단어 결합자)
html = html.replace("</head>", HEAD + "</head>", 1).replace("</body>", BODY_END + "</body>", 1)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)
print(f"{OUT} 저장 ({len(html) / 1e6:.1f} MB)")
