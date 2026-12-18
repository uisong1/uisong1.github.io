"""실행이 끝난 tutorial.ipynb를 GitHub Pages용 웹페이지(index.html)로 바꾼다.

사용법:  python make_html.py                     -> index.html
         python make_html.py 입력.ipynb 출력.html

nbconvert의 HTML(어두운 테마)에 다음을 더한다.
- 첫 화면: 큰 제목, '게임부터 하기 / 결론부터 보기' 버튼, 스크롤하면 바뀌는 결론 그래프(figures/forest.json 사용)
- 코드 접기, 장 번호, 목차 사이드바, 읽은 정도 표시줄
그림은 HTML 안에 넣어서 파일 하나로 열리게 한다."""
import json
import os
import sys

import nbformat
from nbconvert import HTMLExporter
from traitlets.config import Config

SRC = sys.argv[1] if len(sys.argv) > 1 else "tutorial.ipynb"
OUT = sys.argv[2] if len(sys.argv) > 2 else "index.html"
TITLE = "유튜브 제목 어그로 지수: 어그로 제목은 정말 통할까?"
FS = "https://cdn.jsdelivr.net/npm/@fontsource"

HEAD = f"""
<meta name="description" content="한국 유튜브 영상 16,391개로 어그로 제목과 조회수의 관계를 분석한 데이터 사이언스 튜토리얼">
<meta name="color-scheme" content="dark">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css">
<link rel="stylesheet" href="{FS}/hahmlet@5.3.1/700.css">
<link rel="stylesheet" href="{FS}/hahmlet@5.3.1/800.css">
<link rel="stylesheet" href="{FS}/black-han-sans@5.3.1/400.css">
""" + """
<style>
  :root { --bg: #0F1218; --panel: #161B23; --panel-2: #1C222C; --line: #262C36; --ink: #EEF1F5; --text: #C5CDD8;
          --muted: #8A94A3; --red: #FF5468; --cyan: #3CCFF0; --win: #3DDC97; --serif: "Hahmlet", serif;
          --sans: "Pretendard", -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif; }
  html { scroll-behavior: smooth; background: var(--bg); }
  body.jp-Notebook { background: var(--bg); color: var(--text); font-family: var(--sans); }
  body.jp-Notebook main { max-width: 860px; margin: 0 auto; padding: 48px 22px 160px; }
  @media (min-width: 1280px) { body.jp-Notebook main { margin-left: max(300px, calc(50vw - 430px)); } }
  .jp-Cell { padding-left: 0; padding-right: 0; }
  .anchor-link { display: none; }

  /* 글 */
  .jp-RenderedHTMLCommon { font-family: var(--sans); font-size: 17px; line-height: 1.85; color: var(--text); }
  .jp-RenderedHTMLCommon strong { color: var(--ink); }
  .jp-RenderedHTMLCommon a { color: var(--cyan); text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 3px; }
  .jp-RenderedHTMLCommon h1, .jp-RenderedHTMLCommon h2, .jp-RenderedHTMLCommon h3 { color: var(--ink); word-break: keep-all; }
  .jp-RenderedHTMLCommon h2 { font-family: var(--serif); font-weight: 700; font-size: 2.05em; line-height: 1.25; letter-spacing: -.02em;
    margin-top: 3.4em; padding-top: 1.1em; border-top: 1px solid var(--line); }
  .jp-RenderedHTMLCommon h3 { font-family: var(--serif); font-weight: 700; font-size: 1.35em; margin-top: 2.2em; }
  .chnum { display: block; font: 800 14px/1 var(--sans); color: var(--red); letter-spacing: .02em; margin-bottom: 14px; font-variant-numeric: tabular-nums; }
  .jp-RenderedHTMLCommon blockquote { border-left: 2px solid var(--red); background: transparent; color: var(--ink);
    padding: .2em 0 .2em 1.2em; margin: 1.6em 0; font-size: 1.06em; }
  .jp-RenderedHTMLCommon details { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; padding: .7em 1.1em; margin: 1.4em 0; }
  .jp-RenderedHTMLCommon details summary { cursor: pointer; color: var(--ink); }
  .jp-RenderedHTMLCommon code { background: var(--panel-2); color: var(--ink); border-radius: 4px; padding: .1em .35em; }
  /* 글 속 코드 블록 (설치 명령, 폴더 구조): 상자 하나로, 줄마다 배경이 생기지 않게 */
  .jp-RenderedHTMLCommon pre { background: var(--panel) !important; border: 1px solid var(--line); border-radius: 10px;
    padding: .85em 1.05em !important; margin: .9em 0 1.3em !important; overflow-x: auto; white-space: pre !important; font-size: 13.5px; line-height: 1.6; }
  .jp-RenderedHTMLCommon pre code { white-space: inherit !important; background: transparent !important; padding: 0 !important; color: var(--ink); font-size: inherit; }
  .jp-RenderedHTMLCommon hr { border-color: var(--line); }
  .jp-RenderedHTMLCommon img, .jp-RenderedImage img { max-width: 100%; height: auto; }

  /* 표 */
  .jp-RenderedHTMLCommon table { display: block; overflow-x: auto; max-width: 100%; border-collapse: collapse; font-size: 14.5px;
    font-variant-numeric: tabular-nums; color: var(--text); }
  .jp-RenderedHTMLCommon th, .jp-RenderedHTMLCommon td { border: 0; border-bottom: 1px solid var(--line); padding: .5em .8em; background: transparent !important; }
  .jp-RenderedHTMLCommon thead th, .jp-RenderedHTMLCommon tr th { color: var(--muted); font-weight: 600; }
  .jp-RenderedHTMLCommon tr { background: transparent !important; }
  .jp-RenderedHTMLCommon tbody tr:hover td { background: var(--panel) !important; }
  /* 맨 앞 핵심 결과 요약 표: 질문은 진하게, '몇 장' 칸은 줄바꿈 없이 */
  .jp-RenderedHTMLCommon table:has(a.sum-go) td { word-break: keep-all; overflow-wrap: break-word; }
  .jp-RenderedHTMLCommon table:has(a.sum-go) td:first-child { color: var(--ink); font-weight: 600; min-width: 9.5em; }
  .jp-RenderedHTMLCommon table:has(a.sum-go) th:last-child, .jp-RenderedHTMLCommon table:has(a.sum-go) td:last-child { white-space: nowrap; }

  /* 출력 */
  .jp-OutputArea-output { overflow-x: auto; }
  .jp-OutputArea-output pre { font-size: 12.5px; color: var(--muted); border-left: 2px solid var(--line); padding-left: .9em; background: transparent; }
  .jp-RenderedImage { background: var(--bg); }

  /* 코드 접기 */
  .jp-InputArea-editor { background: var(--panel) !important; border: 1px solid var(--line) !important; border-radius: 0 0 10px 10px; }
  details.code-fold { margin: .8em 0; }
  details.code-fold > summary { list-style: none; cursor: pointer; display: flex; align-items: baseline; gap: .7em;
    padding: .62em .95em; border: 1px solid var(--line); border-radius: 10px; background: transparent; color: var(--muted); font-size: 14px; }
  details.code-fold > summary::-webkit-details-marker { display: none; }
  details.code-fold > summary::before { content: "▸"; color: var(--cyan); display: inline-block; transition: transform .15s; }
  details.code-fold[open] > summary::before { transform: rotate(90deg); }
  details.code-fold > summary:hover { border-color: #3A4250; color: var(--text); }
  details.code-fold[open] > summary { border-radius: 10px 10px 0 0; border-bottom-color: transparent; background: var(--panel); }
  .cf-k { font-weight: 700; color: var(--cyan); }
  .cf-l { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .cf-n { font-variant-numeric: tabular-nums; font-size: 13px; }
  #code-toggle { position: fixed; right: 18px; bottom: 18px; z-index: 90; font: 600 14px/1 var(--sans); padding: 11px 15px;
    border-radius: 999px; border: 1px solid var(--line); background: var(--panel); color: var(--ink); cursor: pointer; }
  #code-toggle:hover { border-color: #3A4250; }
  :focus-visible { outline: 2px solid var(--cyan); outline-offset: 2px; }



  /* 첫 화면 플레이어: 어그로 썸네일 + 재생 막대(= 읽은 정도) + 어그로 탐지 */
  .pl { position: relative; border-radius: 16px; overflow: hidden; background: #000; margin: 6px 0 22px;
        box-shadow: 0 30px 80px -30px rgba(255, 84, 104, .35); }
  .pl-thumb { cursor: pointer; position: relative; aspect-ratio: 16 / 9; container-type: inline-size; display: flex; flex-direction: column;
        justify-content: center; padding: 0 7%; gap: .1em;
        background: radial-gradient(110% 90% at 88% 12%, #4a0c12 0%, #17090b 45%, #0b0b0d 75%); }
  .pl-thumb b { font-family: "Black Han Sans", var(--sans); font-weight: 400; line-height: 1.02; letter-spacing: -.01em; word-break: keep-all;
        -webkit-text-stroke: .045em #000; paint-order: stroke fill; text-shadow: .06em .06em 0 var(--red); }
  .pl-y { color: #FFE500; font-size: 14.5cqi; } .pl-w { color: #fff; font-size: 10cqi; }
  .pl-tag { align-self: flex-start; font-family: "Black Han Sans", var(--sans); color: #fff; background: #E5202E; font-size: 6.2cqi;
        padding: .02em .32em .08em; transform: rotate(-2.5deg); margin-bottom: .35em; }
  .pl-dur { position: absolute; right: 2.2%; bottom: 13%; background: rgba(0,0,0,.8); color: #fff; font: 600 2.4cqi/1 var(--sans);
        padding: .35em .45em; border-radius: .3em; font-variant-numeric: tabular-nums; }
  .pl-play { position: absolute; left: 50%; top: 50%; transform: translate(-50%, -50%); width: 13cqi; height: 13cqi; min-width: 56px; min-height: 56px;
        border-radius: 50%; border: 0; background: rgba(0,0,0,.55); cursor: pointer; display: grid; place-items: center;
        backdrop-filter: blur(4px); transition: background .2s, transform .2s, opacity .2s; }
  .pl-play::before { content: ""; margin-left: 12%; border-style: solid; border-width: 1.1em 0 1.1em 1.8em; border-color: transparent transparent transparent #fff; font-size: clamp(9px, 1.3cqi, 15px); }
  .pl-play:hover { background: var(--red); transform: translate(-50%, -50%) scale(1.06); }
  .pl-ui { position: absolute; left: 0; right: 0; bottom: 0; padding: 0 2.2% 1.6%; background: linear-gradient(transparent, rgba(0,0,0,.75)); }
  .pl-bar { position: relative; height: 4px; background: rgba(255,255,255,.25); border-radius: 2px; margin-bottom: 8px; }
  .pl-bar i { position: absolute; left: 0; top: 0; bottom: 0; width: 0; background: var(--red); border-radius: 2px; }
  .pl-bar i::after { content: ""; position: absolute; right: -6px; top: -4px; width: 12px; height: 12px; border-radius: 50%; background: var(--red); }
  .pl-row { display: flex; align-items: center; gap: 14px; color: #fff; font: 600 14px/1 var(--sans); font-variant-numeric: tabular-nums; }
  .pl-row .sp { flex: 1; }
  .pl-p { all: unset; cursor: pointer; width: 0; height: 0; border-style: solid; border-width: 7px 0 7px 12px; border-color: transparent transparent transparent #fff; }
  .pl-x { all: unset; cursor: pointer; font: 700 13px/1 var(--sans); padding: 7px 11px; border-radius: 999px; border: 1px solid rgba(255,255,255,.35); color: #fff; }
  .pl-x[aria-pressed="true"] { background: #FFE500; border-color: #FFE500; color: #000; }
  .pl-x:focus-visible, .pl-play:focus-visible { outline: 2px solid var(--cyan); outline-offset: 2px; }
  .mk { position: relative; display: inline-block; }
  .mk::after { content: attr(data-k); position: absolute; left: 0; top: -1.15em; font: 700 2.3cqi/1 var(--sans); -webkit-text-stroke: 0;
        text-shadow: none; letter-spacing: 0; white-space: nowrap; color: #000; background: #FFE500; padding: .3em .45em; border-radius: .3em;
        opacity: 0; transform: translateY(.3em); transition: opacity .25s, transform .25s; pointer-events: none; }
  .pl-y .mk::after { font-size: .17em; top: -1.15em; } .pl-w .mk::after { font-size: .24em; }
  .pl-tag.mk::after { font-size: .38em; left: calc(100% + .6em); top: 50%; transform: translateY(-50%); }
  .mk-r::after { left: auto; right: 0; }
  .pl.xray .mk { outline: .012em dashed rgba(255,229,0,.9); outline-offset: .06em; }
  .pl.xray .mk::after { opacity: 1; transform: none; }
  .pl.xray .pl-tag.mk::after { transform: translateY(-50%); }
  .pl-score { position: absolute; left: 2.2%; top: 4%; font: 800 2.6cqi/1 var(--sans); color: #000; background: #FFE500; padding: .4em .6em;
        border-radius: .35em; opacity: 0; transition: opacity .25s; }
  .pl.xray .pl-score { opacity: 1; }
  .pl.xray .pl-play { opacity: 0; pointer-events: none; }
  @keyframes stamp { 0% { transform: rotate(-12deg) scale(1.9); opacity: 0; } 60% { transform: rotate(-1deg) scale(.95); opacity: 1; } 100% { transform: rotate(-2.5deg) scale(1); } }
  @keyframes pop { 0% { transform: translateY(.3em) scale(.92); opacity: 0; } 100% { transform: none; opacity: 1; } }
  .pl-tag { animation: stamp .55s cubic-bezier(.2,.8,.2,1) .25s both; }
  .pl-y { animation: pop .45s ease-out .55s both; } .pl-w { animation: pop .45s ease-out .75s both; }

  /* 제목 아래: 채널 줄 + 설명란 (영상 화면처럼) */
  .hero h1 { font-size: clamp(34px, 5.2vw, 58px) !important; margin: .1em 0 .4em !important; }
  .ch-row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin: 0 0 14px !important; }
  .ch-av { flex: none; width: 44px; height: 44px; border-radius: 50%; background: var(--red); color: #fff; display: grid; place-items: center;
        font: 800 18px/1 var(--sans); }
  .ch-txt { flex: 1; min-width: 200px; color: var(--muted); font-size: 15px; line-height: 1.45; }
  .ch-txt strong { display: block; color: var(--ink); font-size: 16.5px; }
  .ch-cta { display: flex; gap: 8px; }
  .ch-cta a { text-decoration: none; font: 700 15px/1 var(--sans); padding: 12px 18px; border-radius: 999px; background: var(--panel-2); color: var(--ink); }
  .ch-cta a.primary { background: var(--ink); color: #0F1218; }
  .ch-cta a:hover { filter: brightness(1.12); }
  .desc { background: var(--panel-2); border-radius: 14px; padding: 14px 18px 6px; margin: 0 0 1.4em; }
  .desc-meta { font: 700 14.5px/1.4 var(--sans); color: var(--ink); margin-bottom: 6px; }
  .desc .deck { font-size: 1.12em !important; margin-top: .2em !important; }
  .desc blockquote { margin: 1em 0 .9em !important; }
  @media (max-width: 700px) { .pl-ui { position: static; background: #000; padding: 8px 12px 10px; } .pl-play { display: none; }
    .pl-dur { bottom: 5%; } .hero h1 { font-size: 30px !important; } .ch-cta { width: 100%; } .ch-cta a { flex: 1; text-align: center; } }
  @media (prefers-reduced-motion: reduce) { .pl-tag, .pl-y, .pl-w { animation: none; } .mk::after, .pl-score { transition: none; } }
  /* 첫 화면 */
  .hero h1 { font-family: var(--serif); font-weight: 800; font-size: clamp(40px, 6.4vw, 74px); line-height: 1.1; letter-spacing: -.035em;
    margin: .3em 0 .45em; color: var(--ink); }
  .hero h1 .t-q { color: var(--red); display: block; }
  .hero .byline { color: var(--muted); font-size: 15px; }
  .hero .byline strong { color: var(--ink); }
  .hero .deck { font-size: 1.3em; line-height: 1.6; color: var(--ink); margin-top: 1.4em; }
  .hero-cta { display: flex; gap: 10px; flex-wrap: wrap; margin: 1.6em 0 2.4em; }
  .hero-cta a { text-decoration: none; font-weight: 700; font-size: 16px; padding: 13px 20px; border-radius: 999px; border: 1px solid var(--line); color: var(--ink); }
  .hero-cta a.primary { background: var(--red); border-color: var(--red); color: #fff; }
  .hero-cta a:hover { border-color: var(--ink); } .hero-cta a.primary:hover { filter: brightness(1.08); }

  /* 스크롤 그래프 */
  .jp-InputArea:has(.story), .jp-RenderedMarkdown:has(.story), .jp-Cell-inputWrapper:has(.story) { overflow: visible !important; }
  .story { position: relative; margin: 2.2em 0 3em; }
  .story-sticky { position: sticky; top: 9vh; height: 58vh; display: flex; flex-direction: column; justify-content: center; }
  .story-sticky svg { width: 100%; height: auto; max-height: 50vh; display: block; }
  .story-key { display: flex; gap: 18px; font-size: 14px; color: var(--muted); margin-top: 8px; }
  .story-key i { display: inline-block; width: 18px; height: 4px; border-radius: 2px; vertical-align: middle; margin-right: 6px; }
  .story-steps { position: relative; margin-top: -30vh; }
  .step { min-height: 78vh; display: flex; align-items: flex-end; padding-bottom: 4vh; }
  .step:last-child { min-height: 60vh; }
  .step-card { max-width: 520px; background: rgba(22, 27, 35, .96); border: 1px solid var(--line); border-radius: 14px;
    padding: 16px 20px; font-size: 17px; line-height: 1.7; color: var(--ink); }
  .step-card b { color: var(--red); }
  .story text { font-family: var(--sans); fill: var(--muted); font-size: 14px; }
  .story .row-label { fill: var(--ink); font-size: 17px; font-weight: 700; }
  .story .ci-label { fill: var(--ink); font-size: 14px; font-weight: 700; font-variant-numeric: tabular-nums; }
  .story .note { fill: var(--red); font-size: 14px; font-weight: 700; }
  .story .ci-label, .story .note { transition: opacity .4s; }

  /* 게임·측정기 (노트북 안에서 만든 위젯) 어두운 색으로 */
  body.jp-Notebook .qz { --qz-bg: var(--panel); --qz-card: var(--panel-2); --qz-line: var(--line); --qz-ink: var(--ink);
    --qz-muted: var(--muted); --qz-win: var(--win); --qz-lose: var(--red); --qz-hl: var(--cyan); }
  body.jp-Notebook .qz-btn { background: var(--ink); color: var(--bg); }
  body.jp-Notebook .am { --am-bg: var(--panel); --am-card: var(--panel-2); --am-line: var(--line); --am-ink: var(--ink);
    --am-muted: var(--muted); --am-hl: rgba(255, 84, 104, .28); --am-acc: var(--red); }
  body.jp-Notebook .am mark small { color: #FF8A98; }

  /* 목차 */
  #toc { display: none; }
  @media (min-width: 1280px) {
    #toc { display: block; position: fixed; top: 34px; left: max(16px, calc(50vw - 720px)); width: 250px;
      max-height: calc(100vh - 68px); overflow-y: auto; font-size: 13.5px; line-height: 1.45; padding-right: 8px; }
  }
  #toc .toc-title { font-weight: 700; color: var(--ink); font-size: 13px; margin-bottom: 10px; }
  #toc a { display: block; color: var(--muted); text-decoration: none; padding: 3px 0 3px 12px; border-left: 2px solid var(--line); }
  #toc a.h3 { padding-left: 24px; font-size: 12.5px; }
  #toc a:hover { color: var(--text); }
  #toc a.active { color: var(--cyan); border-left-color: var(--cyan); font-weight: 600; }
  #progress { position: fixed; top: 0; left: 0; height: 2px; width: 0; background: var(--red); z-index: 100; }

  @media (max-width: 700px) {
    body.jp-Notebook main { padding: 26px 16px 110px; }
    .jp-RenderedHTMLCommon { font-size: 16px; }
    .jp-RenderedHTMLCommon h2 { font-size: 1.6em; }
    .jp-RenderedHTMLCommon table { font-size: 13px; }
    /* 요약 표는 좁은 화면에서 한 줄씩 카드처럼: 질문 -> 답 -> 몇 장 */
    .jp-RenderedHTMLCommon table:has(a.sum-go) { font-size: 14.5px; }
    .jp-RenderedHTMLCommon table:has(a.sum-go) thead { display: none; }
    .jp-RenderedHTMLCommon table:has(a.sum-go) tbody, .jp-RenderedHTMLCommon table:has(a.sum-go) tr,
    .jp-RenderedHTMLCommon table:has(a.sum-go) td { display: block; }
    .jp-RenderedHTMLCommon table:has(a.sum-go) tr { padding: .8em 0; border-bottom: 1px solid var(--line); }
    .jp-RenderedHTMLCommon table:has(a.sum-go) td { border: 0; padding: .15em 0; text-align: left !important; min-width: 0; }
    .jp-RenderedHTMLCommon table:has(a.sum-go) td:first-child { margin-bottom: .2em; }
    .jp-RenderedHTMLCommon table:has(a.sum-go) td:last-child { font-size: 13px; color: var(--muted); }
    .jp-RenderedHTMLCommon table:has(a.sum-go) td:last-child::before { content: "자세히: "; }
    .jp-InputArea-editor pre { font-size: 11.5px; }
    .story-sticky { top: 6vh; height: 50vh; }
    .step-card { font-size: 16px; }
  }
  @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } details.code-fold > summary::before, .story .ci-label, .story .note { transition: none; } }
  @media (max-width: 700px) { #code-toggle { display: none; } .story text { font-size: 13px; } .story .row-label { font-size: 15px; } .story .ci-label, .story .note { font-size: 12.5px; } }
  @media print { #code-toggle, #toc, #progress { display: none; } }
</style>
"""

BODY_END = """
<div id="progress"></div>
<nav id="toc" aria-label="목차"><div class="toc-title">목차</div></nav>
<script>
// 목차와 읽은 정도 표시줄
(function () {
  const toc = document.getElementById("toc"), bar = document.getElementById("progress");
  const heads = [...document.querySelectorAll(".jp-RenderedMarkdown h2, .jp-RenderedMarkdown h3")];
  const links = heads.map(h => {
    const a = document.createElement("a");
    a.textContent = h.textContent.replace("¶", "").trim();
    a.href = "#" + h.id; a.className = h.tagName.toLowerCase();
    a.addEventListener("click", e => { e.preventDefault(); h.scrollIntoView({ behavior: "smooth" }); });
    toc.appendChild(a); return a;
  });
  function update() {
    let current = 0;
    heads.forEach((h, i) => { if (h.getBoundingClientRect().top < 140) current = i; });
    links.forEach((a, i) => a.classList.toggle("active", i === current));
    const max = document.documentElement.scrollHeight - innerHeight;
    bar.style.width = (max > 0 ? (100 * scrollY) / max : 0) + "%";
  }
  addEventListener("scroll", update, { passive: true }); update();
})();

// 장 번호를 제목 위로
document.querySelectorAll(".jp-RenderedMarkdown h2").forEach(h => {
  const t = h.firstChild; if (!t || t.nodeType !== 3) return;
  const m = t.nodeValue.match(/^(\\d+)\\.\\s*/); if (!m) return;
  t.nodeValue = t.nodeValue.slice(m[0].length);
  const s = document.createElement("span"); s.className = "chnum"; s.textContent = m[1] + "장";
  h.prepend(s);
});


// 코드 접기: 코드 셀마다 첫 주석을 제목으로 보여 주고, 누르면 펼친다
(function () {
  let n = 0;
  document.querySelectorAll(".jp-CodeCell").forEach(cell => {
    const input = cell.querySelector(":scope > .jp-Cell-inputWrapper");
    const pre = input && input.querySelector("pre");
    if (!pre) return;
    const lines = pre.textContent.replace(/\\n+$/, "").split("\\n");
    const comment = lines.map(l => l.trim()).find(l => l.startsWith("#"));
    const d = document.createElement("details"), s = document.createElement("summary");
    d.className = "code-fold";
    s.innerHTML = '<span class="cf-k">코드</span><span class="cf-l"></span><span class="cf-n"></span>';
    s.querySelector(".cf-l").textContent = comment ? comment.replace(/^#+\\s*/, "") : "";
    s.querySelector(".cf-n").textContent = lines.length + "줄";
    input.before(d); d.append(s, input); n++;
  });
  const b = document.createElement("button");
  b.id = "code-toggle"; b.type = "button";
  const set = open => {
    document.querySelectorAll("details.code-fold").forEach(d => { d.open = open; });
    b.textContent = open ? "코드 모두 접기" : "코드 모두 펼치기 (" + n + "개)";
    b.setAttribute("aria-pressed", String(open));
  };
  b.addEventListener("click", () => set(b.getAttribute("aria-pressed") !== "true"));
  set(false); document.body.append(b);
})();
</script>
"""

STORY_JS = """
<script>
// 첫 화면 스크롤 그래프: 영상 단위(회색) -> 채널 고려(빨강)
(function () {
  const DATA = __FOREST__, FIELDS = ["뉴스", "게임", "테크", "먹방"];
  const svg = document.getElementById("story-svg"); if (!svg) return;
  const narrow = svg.clientWidth < 560;                 // 휴대폰에서는 좁은 좌표계로 그려서 글자를 키운다
  const NS = "http://www.w3.org/2000/svg", W = narrow ? 400 : 800, H = 380, L = narrow ? 52 : 90, R = narrow ? 100 : 150, T = 30, B = 46;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const vals = DATA.flatMap(r => [r["하한"], r["상한"]]).map(v => v * 100);
  const lo = Math.min(-20, Math.floor(Math.min(...vals) / 20) * 20), hi = Math.max(60, Math.ceil(Math.max(...vals) / 20) * 20);
  const x = v => L + (v - lo) / (hi - lo) * (W - L - R), rowH = (H - T - B) / FIELDS.length;
  const el = (tag, attrs, parent = svg) => { const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };
  for (let v = lo; v <= hi; v += 20) {
    el("line", { x1: x(v), x2: x(v), y1: T - 10, y2: H - B + 6, stroke: v === 0 ? "#C5CDD8" : "#262C36", "stroke-width": v === 0 ? 1.5 : 1 });
    el("text", { x: x(v), y: H - B + 28, "text-anchor": "middle" }).textContent = (v > 0 ? "+" : "") + v + "%";
  }
  const get = (f, m) => DATA.find(r => r["분야"] === f && r["방법"].startsWith(m));
  const rows = FIELDS.map((f, i) => {
    const y = T + rowH * (i + .5), g = get(f, "영상"), c = get(f, "채널");
    el("text", { x: 0, y: y + 6, class: "row-label" }).textContent = f;
    const gl = el("rect", { y: y - 16, height: 6, rx: 3, fill: "#7C8594" });
    const gd = el("circle", { cy: y - 13, r: 6, fill: "#7C8594" });
    const cl = el("rect", { y: y + 6, height: 8, rx: 4, fill: "#FF5468" });
    const cd = el("circle", { cy: y + 10, r: 7.5, fill: "#FF5468" });
    const lab = el("text", { x: W - R + 14, y: y + 15, class: "ci-label", opacity: 0 });
    const fmt = v => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(Math.round(v * 100)) + "%";
    lab.textContent = fmt(c["하한"]) + " ~ " + fmt(c["상한"]);
    const note = el("text", { x: W - R + 14, y: y - 8, class: "note", opacity: 0 });
    note.textContent = f === "뉴스" ? "정말 모른다" : "있어도 작다";
    return { g, c, gl, gd, cl, cd, lab, note };
  });
  const setBar = (rect, dot, a, b, m) => { rect.setAttribute("x", x(a)); rect.setAttribute("width", Math.max(0, x(b) - x(a))); dot.setAttribute("cx", x(m)); };
  let cur = { t: 0 }, anim;
  function draw(t, s) {               // t: 0 = 빨강이 회색과 같은 자리, 1 = 채널 고려 구간
    rows.forEach(r => {
      const g = r.g, c = r.c, mix = (p, q) => (p + (q - p) * t) * 100;
      setBar(r.gl, r.gd, g["하한"] * 100, g["상한"] * 100, g["변화율"] * 100);
      setBar(r.cl, r.cd, mix(g["하한"], c["하한"]), mix(g["상한"], c["상한"]), mix(g["변화율"], c["변화율"]));
      const show = t > 0.02;
      r.cl.setAttribute("opacity", show ? 1 : 0); r.cd.setAttribute("opacity", show ? 1 : 0);
      r.gl.setAttribute("opacity", s === 2 ? .35 : 1); r.gd.setAttribute("opacity", s === 2 ? .35 : 1);
      r.lab.setAttribute("opacity", s >= 1 && t > .98 ? 1 : 0); r.note.setAttribute("opacity", s === 2 ? 1 : 0);
    });
  }
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let state = 0;
  function go(s) {
    state = s; const target = s === 0 ? 0 : 1;
    cancelAnimationFrame(anim);
    if (reduce) { cur.t = target; draw(target, s); return; }
    const from = cur.t, t0 = performance.now(), dur = 900;
    const step = now => { const k = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      cur.t = from + (target - from) * e; draw(cur.t, s); if (k < 1) anim = requestAnimationFrame(step); };
    anim = requestAnimationFrame(step);
  }
  draw(0, 0);
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) go(+e.target.dataset.s); }),
    { rootMargin: "-55% 0px -35% 0px" });
  document.querySelectorAll(".step").forEach(s => io.observe(s));
})();

// 첫 화면 버튼: 게임 / 결론
(function () {
  const quiz = [...document.querySelectorAll(".jp-RenderedMarkdown h3")].find(h => h.textContent.includes("먼저 맞혀 보기"));
  if (quiz) quiz.id = "quiz";
})();
</script>
"""


def pct(v):
    r = round(v * 100)
    return ("+" if r > 0 else "−" if r < 0 else "") + f"{abs(r)}%"


def story_html(forest):
    news_v = next(r for r in forest if r["분야"] == "뉴스" and r["방법"].startswith("영상"))
    news_c = next(r for r in forest if r["분야"] == "뉴스" and r["방법"].startswith("채널"))
    return f"""
<section class="story" id="story" aria-label="결론 그래프: 영상 단위와 채널 고려 비교">
  <div class="story-sticky">
    <svg id="story-svg" viewBox="0 0 800 380" role="img" aria-label="분야별 어그로 효과의 95% 신뢰구간. 영상 단위로는 뉴스만 0보다 크지만, 채널을 고려하면 뉴스 구간이 {pct(news_c['하한'])}에서 {pct(news_c['상한'])}로 넓어져 0을 포함한다."></svg>
    <div class="story-key"><span><i style="background:#7C8594"></i>영상 단위 (영상을 하나하나 셈)</span><span><i style="background:#FF5468"></i>채널 고려</span></div>
  </div>
  <div class="story-steps">
    <div class="step" data-s="0"><div class="step-card">영상 16,391개를 하나하나 따로 세면, 어그로 제목이 확실히 잘 되는 분야는 뉴스뿐이다. <b>평소보다 {pct(news_v['변화율'])}</b>.</div></div>
    <div class="step" data-s="1"><div class="step-card">그런데 같은 채널 영상끼리는 서로 닮았다. 같은 사람이 제목을 짓고 같은 구독자가 본다. 채널을 단위로 다시 계산하면 구간이 이렇게 넓어진다.</div></div>
    <div class="step" data-s="2"><div class="step-card">뉴스는 <b>{pct(news_c['하한'])} ~ {pct(news_c['상한'])}</b>로 0을 포함한다. 정말 모른다는 뜻이다. 게임·테크·먹방은 효과가 있더라도 ±10% 안팎이다. 왜 이렇게 되는지는 5장에서 차근차근 따라간다.</div></div>
  </div>
</section>
"""


def hero_js():
    # 첫 셀을 영상 화면처럼: 플레이어(어그로 썸네일) -> 제목 -> 채널 줄(이름 + 버튼) -> 설명란
    return """
<script>
(function () {
  const first = document.querySelector(".jp-RenderedMarkdown"); if (!first) return;
  first.classList.add("hero");
  const h1 = first.querySelector("h1"); if (!h1) return;
  const [a, b] = h1.firstChild.nodeValue.split(": ");
  if (b) { h1.firstChild.nodeValue = a; const q = document.createElement("span"); q.className = "t-q"; q.textContent = b; h1.insertBefore(q, h1.firstChild.nextSibling); }

  h1.insertAdjacentHTML("beforebegin", `
    <div class="pl" id="player">
      <div class="pl-thumb" aria-label="어그로 제목 예시 썸네일: [속보] 충격 실화?! 조회수 폭발">
        <span class="pl-score">어그로 지수 5 / 7</span>
        <span class="pl-tag mk" data-k="낚시 괄호">[속보]</span>
        <b class="pl-y"><span class="mk" data-k="자극 단어">충격 실화</span><span class="mk mk-r" data-k="물음표·느낌표">?!</span></b>
        <b class="pl-w">조회수 폭발 <span class="mk mk-r" data-k="이모지">😱</span></b>
        <span class="pl-dur">25:00</span>
      </div>
      <div class="pl-ui">
        <div class="pl-bar" aria-hidden="true"><i></i></div>
        <div class="pl-row"><button class="pl-p" type="button" aria-label="결론부터 보기"></button><span class="pl-t">0:00 / 25:00</span><span class="sp"></span>
          <button class="pl-x" type="button" aria-pressed="false">🔍 어그로 탐지</button></div>
      </div>
    </div>`);

  const by = h1.nextElementSibling;
  if (by) {
    by.classList.add("ch-row");
    by.innerHTML = '<span class="ch-av" aria-hidden="true">김</span><span class="ch-txt">' + by.innerHTML.replace(" · ", "") + '</span>' +
      '<span class="ch-cta"><a class="primary" href="#quiz">게임부터 하기</a><a href="#story">결론부터 보기</a></span>';
    const box = document.createElement("div"); box.className = "desc";
    box.innerHTML = '<div class="desc-meta">영상 16,391개 · 채널 48개 · 2023~2026년 · 읽는 데 25분</div>';
    by.after(box);
    let el = box.nextElementSibling, k = 0;
    while (el && el.tagName !== "SECTION" && !el.querySelector("img")) {
      const nx = el.nextElementSibling; if (k === 0) el.classList.add("deck"); box.append(el); k++;
      if (el.tagName === "BLOCKQUOTE") break; el = nx;
    }
  }

  const pl = document.getElementById("player");
  const toStory = () => document.getElementById("story").scrollIntoView({ behavior: "smooth" });
  pl.querySelector(".pl-p").addEventListener("click", toStory);
  pl.querySelector(".pl-thumb").addEventListener("click", e => { if (!pl.classList.contains("xray")) toStory(); });
  const x = pl.querySelector(".pl-x");
  x.addEventListener("click", () => { const on = x.getAttribute("aria-pressed") !== "true";
    x.setAttribute("aria-pressed", String(on)); pl.classList.toggle("xray", on); });
  const bar = pl.querySelector(".pl-bar i"), t = pl.querySelector(".pl-t");
  function sync() {      // 재생 막대 = 페이지를 읽은 정도, 시간 = 25분 중 어디쯤
    const max = document.documentElement.scrollHeight - innerHeight, r = max > 0 ? Math.min(1, scrollY / max) : 0;
    bar.style.width = (100 * r) + "%";
    const sec = Math.round(r * 1500); t.textContent = Math.floor(sec / 60) + ":" + String(sec % 60).padStart(2, "0") + " / 25:00";
  }
  addEventListener("scroll", sync, { passive: true }); sync();
})();
</script>"""


nb = nbformat.read(SRC, as_version=4)
nb.metadata["title"] = TITLE
config = Config()
config.TagRemovePreprocessor.enabled = True
config.TagRemovePreprocessor.remove_input_tags = {"hide-input"}   # 'hide-input' 태그 셀은 코드를 숨기고 결과만
exporter = HTMLExporter(config=config, template_name="lab", theme="dark", embed_images=True,
                        exclude_input_prompt=True, exclude_output_prompt=True)
base = os.path.dirname(os.path.abspath(SRC))
html, _ = exporter.from_notebook_node(nb, resources={"metadata": {"path": base}})

# 맨 위 그림(그림 7)을 스크롤 그래프로 바꾼다
forest_path = os.path.join(base, "figures", "forest.json")
story_js = ""
if os.path.exists(forest_path):
    forest = json.load(open(forest_path, encoding="utf-8"))
    start = html.find('<img alt="그림 7.')
    p0, p1 = html.rfind("<p>", 0, start), html.find("</p>", start) + len("</p>")
    if start > 0 and p0 > 0:
        html = html[:p0] + story_html(forest) + html[p1:]
        story_js = STORY_JS.replace("__FOREST__", json.dumps(forest, ensure_ascii=False))

html = html.replace("-&gt;", "-&#8288;&gt;")   # 글의 '->'가 줄 끝에서 '-'와 '>'로 갈라지지 않게
html = html.replace("</head>", HEAD + "</head>", 1)
html = html.replace("</body>", BODY_END + hero_js() + story_js + "</body>", 1)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(html)
print(f"{OUT} 저장 ({len(html) / 1e6:.1f} MB)")
