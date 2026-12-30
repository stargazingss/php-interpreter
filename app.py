from __future__ import annotations
import html
import re
import textwrap
from typing import Any
import streamlit as st
from app_core.interpreter_adapter import run_interpreter

st.set_page_config(
    page_title="PHP Interpreter Studio",
    page_icon="🐘",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CATEGORIES = [
    "Simple Statement",
    "Simple Arithmetic Expression",
    "Simple Conditional IF with Block",
    "Simple Looping",
]

DEFAULT_SOURCE = "<?php\nPRINT \"Hello, world!\\n\";\nECHO \"Welcome to PHP Interpreter Studio\";\n?>"

CATEGORY_GUIDANCE = {
    "Simple Statement": (
        "PRINT, ECHO, and string literals. Use this component "
        "for basic text output statements."
    ),
    "Simple Arithmetic Expression": (
        "Variable assignments, arithmetic operators (+, -, *, /), "
        "concatenation (.), PRINT, and ECHO."
    ),
    "Simple Conditional IF with Block": (
        "Variable assignments, PRINT/ECHO, IF, ELSE, code blocks {}, "
        "and the comparison operators supported by this component."
    ),
    "Simple Looping": (
        "Variable assignments, arithmetic operations, IF/ELSE, "
        "WHILE, FOR, increment/decrement, and supported comparisons."
    ),
}

# SESSION STATE
if "php_editor" not in st.session_state:
    st.session_state.php_editor = DEFAULT_SOURCE

if "php_result" not in st.session_state:
    st.session_state.php_result = None

if "php_result_category" not in st.session_state:
    st.session_state.php_result_category = None


def clear_editor() -> None:
    st.session_state.php_editor = ""
    st.session_state.php_result = None
    st.session_state.php_result_category = None


def render_html(content: str) -> None:
    st.markdown(textwrap.dedent(content).strip(), unsafe_allow_html=True)


def format_output_for_display(value: Any, width: int = 82) -> str:
    raw = str(value or "")
    formatted_lines: list[str] = []

    for line in raw.splitlines():
        if not line.strip():
            formatted_lines.append("")
            continue

        heading_match = re.match(r"^(\s*List of\b.*?:)(?:\s*)(.*)$", line, re.IGNORECASE)
        if heading_match and heading_match.group(2).strip():
            formatted_lines.append(heading_match.group(1).strip())
            line = heading_match.group(2).strip()

        formatted_lines.append(
            textwrap.fill(
                line.strip(),
                width=width,
                break_long_words=True,
                break_on_hyphens=False,
                replace_whitespace=True,
                drop_whitespace=True,
            )
        )

    return "\n".join(formatted_lines)

def normalize_result(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        return {
            "tokens": [],
            "ast": None,
            "output": "",
            "errors": [
                "The interpreter returned an unexpected result. "
                "Expected a dictionary."
            ],
        }

    errors = value.get("errors", [])
    if errors is None:
        errors = []
    elif not isinstance(errors, list):
        errors = [str(errors)]

    return {
        "tokens": value.get("tokens", []) or [],
        "ast": value.get("ast"),
        "output": value.get("output", "") or "",
        "errors": errors,
    }

#CSS
st.markdown(
    textwrap.dedent(
        """
        <style>
        :root {
            --ink: #244765;
            --muted: #7892A8;
            --blue: #78B9E4;
            --blue-deep: #4D91C2;
            --glass-line: rgba(255, 255, 255, .78);
        }

        .stApp {
            background:
                radial-gradient(ellipse at 12% 7%, rgba(255,255,255,.98) 0%, rgba(255,255,255,0) 34%),
                radial-gradient(ellipse at 88% 18%, rgba(193,225,247,.58) 0%, rgba(193,225,247,0) 37%),
                radial-gradient(ellipse at 50% 100%, rgba(216,237,252,.72) 0%, rgba(216,237,252,0) 44%),
                linear-gradient(135deg, #F8FBFE 0%, #EDF6FC 48%, #DCECF8 100%);
            background-attachment: fixed;
            color: var(--ink);
        }

        [data-testid="stHeader"] { background: rgba(248,252,255,.38); }
        [data-testid="stToolbar"] { right: 1rem; }

        [data-testid="stMainBlockContainer"], .block-container {
            width: min(100% - 3.5rem, 1120px) !important;
            max-width: 1120px !important;
            padding-top: 2rem !important;
            padding-bottom: 4.5rem !important;
            margin-left: auto !important;
            margin-right: auto !important;
        }

        /* Hero: luminous frosted glass with restrained blue highlights */
        .hero-card {
            position: relative;
            isolation: isolate;
            overflow: hidden;
            padding: 2.15rem 2.35rem;
            margin-bottom: 1.65rem;
            margin-top: 1.65rem;
            border: 1px solid rgba(255,255,255,.92);
            border-radius: 25px;
            background: linear-gradient(125deg, rgba(255,255,255,.78), rgba(226,241,252,.53));
            box-shadow: 0 18px 48px rgba(65,111,145,.10), 0 3px 10px rgba(65,111,145,.035), inset 0 1px 0 rgba(255,255,255,.98);
            backdrop-filter: blur(28px) saturate(135%);
            -webkit-backdrop-filter: blur(28px) saturate(135%);
        }
        .hero-card::before {
            content: "";
            position: absolute;
            z-index: -1;
            width: 310px; height: 310px;
            top: -205px; right: -65px;
            border-radius: 50%;
            background: radial-gradient(circle, rgba(255,255,255,.95), rgba(183,220,245,.26) 68%, transparent 70%);
        }
        .hero-card::after {
            content: "";
            position: absolute;
            z-index: -1;
            width: 190px; height: 190px;
            right: 18%; bottom: -165px;
            border-radius: 50%;
            background: rgba(255,255,255,.26);
            filter: blur(5px);
        }
        .hero-eyebrow {
            color: #6799BD;
            font-size: .66rem;
            font-weight: 800;
            letter-spacing: .19em;
            text-transform: uppercase;
            margin-bottom: .75rem;
        }
        .hero-title {
            color: #244D70;
            font-size: clamp(1.85rem, 3vw, 2.35rem);
            font-weight: 820;
            letter-spacing: -.045em;
            line-height: 1.2;
            margin: 0;
        }
        .hero-description {
            color: #718CA3;
            font-size: .91rem;
            line-height: 1.7;
            margin: .7rem 0 0;
        }

        .section-title {
            color: #2B5576;
            font-size: 1.12rem;
            font-weight: 780;
            letter-spacing: -.025em;
            line-height: 1.4;
            margin: 0 0 .38rem;
        }
        .section-description {
            color: #8098AC;
            font-size: .82rem;
            line-height: 1.7;
            margin: 0 0 1rem;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            position: relative !important;
            box-sizing: border-box !important;
            width: 100% !important;
            padding: 1.3rem 1.4rem 1.4rem !important;
            margin: .35rem 0 1.15rem !important;
            overflow: visible !important;
            border: 1px solid rgba(255,255,255,.94) !important;
            border-radius: 23px !important;
            background: linear-gradient(145deg,
                rgba(255,255,255,.66) 0%,
                rgba(246,251,255,.48) 48%,
                rgba(226,241,252,.40) 100%) !important;
            box-shadow:
                0 18px 46px rgba(76,119,150,.075),
                0 4px 13px rgba(76,119,150,.035),
                inset 0 1px 0 rgba(255,255,255,.98) !important;
            backdrop-filter: blur(28px) saturate(140%) !important;
            -webkit-backdrop-filter: blur(28px) saturate(140%) !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] > div {
            width: 100% !important;
            padding: 0 !important;
            border: 0 !important;
            border-radius: 0 !important;
            background: transparent !important;
            box-shadow: none !important;
            backdrop-filter: none !important;
            -webkit-backdrop-filter: none !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"] {
            gap: .9rem !important;
        }
        [data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"] {
            gap: .9rem !important;
        }

        label {
            color: #496D89 !important;
            font-weight: 680 !important;
            font-size: .82rem !important;
        }
        div[data-testid="stSelectbox"] [data-baseweb="select"] > div {
            min-height: 44px;
            background: rgba(255,255,255,.68);
            border: 1px solid rgba(255,255,255,.94);
            border-radius: 12px;
            box-shadow: 0 5px 16px rgba(72,115,147,.045), inset 0 1px 0 rgba(255,255,255,.9);
        }

        .guidance-card {
            padding: 1rem 1.15rem;
            margin: .4rem 0 1rem;
            border: 1px solid rgba(255,255,255,.88);
            border-radius: 15px;
            background: linear-gradient(125deg, rgba(255,255,255,.57), rgba(230,243,253,.42));
            color: #66839A;
            font-size: .82rem;
            line-height: 1.75;
            box-shadow: 0 7px 20px rgba(67,111,143,.045), inset 0 1px 0 rgba(255,255,255,.9);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
        }
        .guidance-title { color: #477DA5; font-weight: 760; }
        .guidance-note { color: #849BAE; }

        div[data-testid="stTextArea"] textarea {
            min-height: 290px;
            background: linear-gradient(145deg, #243F59, #1F394F) !important;
            color: #EAF5FC !important;
            border: 1px solid rgba(191,220,240,.72) !important;
            border-radius: 15px !important;
            padding: 1.15rem !important;
            font-family: "Consolas", "SFMono-Regular", "Menlo", monospace !important;
            font-size: .9rem !important;
            line-height: 1.75 !important;
            caret-color: #A9D8F5;
            color-scheme: dark;
            box-shadow: 0 12px 28px rgba(30,61,84,.13), inset 0 1px 0 rgba(255,255,255,.08);
        }
        div[data-testid="stTextArea"] textarea::placeholder {
            color: rgba(220,237,249,.58) !important;
            opacity: 1 !important;
        }
        div[data-testid="stTextArea"] textarea:focus {
            border-color: #A7D0EB !important;
            box-shadow: 0 0 0 3px rgba(111,171,210,.13), 0 12px 28px rgba(30,61,84,.13) !important;
        }

        .stButton > button {
            min-height: 43px;
            border-radius: 12px;
            font-size: .84rem;
            font-weight: 720;
            border: 1px solid rgba(255,255,255,.9);
            box-shadow: 0 7px 18px rgba(64,105,135,.08);
            transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            border-color: #A9CDE5;
            box-shadow: 0 10px 22px rgba(64,105,135,.12);
        }
        .stButton > button[kind="primary"] {
            color: #FFFFFF !important;
            background: linear-gradient(115deg, #83C1E5, #579BCB) !important;
            border: 1px solid rgba(255,255,255,.45) !important;
        }
        .stButton > button[kind="secondary"] {
            color: #456B88 !important;
            background: rgba(255,255,255,.72) !important;
        }

        .output-box {
            display: block !important;
            box-sizing: border-box !important;
            width: 100% !important;
            max-width: 100% !important;
            min-width: 0 !important;
            min-height: 120px;
            margin: 12px 0 8px;
            padding: 22px 24px;
            border-radius: 18px;
            border: 1px solid rgba(255,255,255,.94);
            background: linear-gradient(135deg,
                rgba(255,255,255,.76), rgba(224,241,253,.56));
            box-shadow: 0 12px 30px rgba(75,120,150,.065),
                inset 0 1px 0 rgba(255,255,255,.96);
            color: #365D7C;
            font-family: "Consolas", "Menlo", monospace;
            font-size: 13px;
            line-height: 1.9;
            white-space: pre-wrap !important;
            overflow-wrap: anywhere !important;
            word-break: normal !important;
            overflow-x: hidden !important;
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
        }
        .output-box.output-empty {
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }
        .output-placeholder {
            display: block;
            width: 100%;
            text-align: center !important;
            color: #91A7B9;
            font-style: italic;
            margin: 0;
            padding: 0;
        }

        /*COMPILER ANALYSIS 50% TAB COLUMNS */
        div[data-testid="stTabs"] {
            width: 100% !important;
            max-width: 100% !important;
            min-width: 0 !important;
            margin-top: 18px !important;
        }

        div[data-testid="stTabs"] [data-baseweb="tab-list"],
        div[data-testid="stTabs"] [role="tablist"] {
            display: grid !important;
            grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) !important;
            grid-auto-flow: column !important;
            align-items: stretch !important;
            justify-content: stretch !important;
            gap: 0 !important;
            width: 100% !important;
            max-width: 100% !important;
            box-sizing: border-box !important;
            padding: 5px !important;
            border: 1px solid rgba(255,255,255,.94) !important;
            border-radius: 17px !important;
            background: linear-gradient(135deg,
                rgba(255,255,255,.68), rgba(221,239,252,.48)) !important;
            box-shadow: 0 8px 22px rgba(75,120,150,.055),
                inset 0 1px 0 rgba(255,255,255,.96) !important;
            backdrop-filter: blur(20px) saturate(135%) !important;
            -webkit-backdrop-filter: blur(20px) saturate(135%) !important;
        }

        div[data-testid="stTabs"] [data-baseweb="tab-list"] > button,
        div[data-testid="stTabs"] [role="tablist"] > button[role="tab"] {
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            box-sizing: border-box !important;
            width: 100% !important;
            min-width: 0 !important;
            max-width: none !important;
            min-height: 46px !important;
            margin: 0 !important;
            padding: 10px 12px !important;
            border: 1px solid transparent !important;
            border-radius: 12px !important;
            background: transparent !important;
            color: #718BA1 !important;
            text-align: center !important;
            font-size: 14px !important;
            font-weight: 650 !important;
            white-space: nowrap !important;
            box-shadow: none !important;
        }

        div[data-testid="stTabs"] [role="tab"] > div,
        div[data-testid="stTabs"] [role="tab"] [data-testid="stMarkdownContainer"],
        div[data-testid="stTabs"] [role="tab"] p,
        div[data-testid="stTabs"] [role="tab"] span {
            display: block !important;
            width: auto !important;
            max-width: 100% !important;
            margin: 0 !important;
            padding: 0 !important;
            text-align: center !important;
        }

        div[data-testid="stTabs"] [role="tab"]:hover {
            color: #39799F !important;
            background: rgba(255,255,255,.48) !important;
        }
        div[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
            color: #D94B63 !important;
            background: rgba(255,255,255,.56) !important;
            border-color: transparent transparent #D94B63 transparent !important;
            border-bottom-width: 3px !important;
            border-radius: 10px 10px 2px 2px !important;
        }
        div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
        div[data-testid="stTabs"] [data-baseweb="tab-border"] {
            display: none !important;
        }

        [data-testid="stDataFrame"], [data-testid="stJson"] {
            overflow: hidden;
            border: 1px solid rgba(255,255,255,.88);
            border-radius: 15px;
            background: rgba(255,255,255,.62);
            box-shadow: 0 7px 20px rgba(67,108,137,.045);
        }
        [data-testid="stJson"] { padding: .75rem; }
        .stAlert { border-radius: 13px; }
        .stCaption { color: #8198AB !important; }
        footer { visibility: hidden; }

        @media (max-width: 768px) {
            [data-testid="stMainBlockContainer"], .block-container {
                width: calc(100% - 1.25rem) !important;
                padding-top: 1rem !important;
                padding-bottom: 2.5rem !important;
            }
            .hero-card { padding: 1.5rem; border-radius: 20px; }
            .hero-title { font-size: 1.75rem; }
            div[data-testid="stTabs"] [role="tab"] {
                min-height: 42px !important;
                padding: .55rem .2rem !important;
                font-size: .72rem !important;
            }
        }
        </style>
        """
    ),
    unsafe_allow_html=True,
)

# HERO HEADER
render_html(
    """
    <div class="hero-card">
        <div class="hero-eyebrow">
            PLY · LEXICAL ANALYSIS · SYNTAX ANALYSIS · RUNTIME
        </div>
        <h1 class="hero-title">PHP Interpreter Studio</h1>
        <p class="hero-description">
            A lightweight PHP-like language playground.
            Write, analyze, and execute your code.
        </p>
    </div>
    """
)

# PROGRAM WORKSPACE
with st.container(border=True):
    render_html(
        """
        <div class="section-title">Program Workspace</div>
        <div class="section-description">
            Select one of the four implemented language components,
            then write your own program using its supported grammar.
        </div>
        """
    )

    category = st.selectbox(
        "Program Category",
        CATEGORIES,
        key="php_category",
    )

    render_html(
        f"""
        <div class="guidance-card">
            <span class="guidance-title">Supported Syntax</span><br>
            {html.escape(CATEGORY_GUIDANCE[category])}
            <br>
            <span class="guidance-note">
                Examples are not fixed inputs. You can change values,
                variable names, expressions, and supported statements
                freely, as long as they follow the selected grammar.
            </span>
        </div>
        """
    )

    st.text_area(
        "Code Editor",
        key="php_editor",
        height=290,
        placeholder="Write your PHP-like source code here...",
    )

    run_col, clear_col, _ = st.columns([1.3, 1.3, 5.4], gap="small")

    with run_col:
        run_clicked = st.button(
            "▶  Run Code",
            type="primary",
            use_container_width=True,
        )

    with clear_col:
        st.button(
            "Clear Code",
            type="secondary",
            use_container_width=True,
            on_click=clear_editor,
        )

# RUN INTERPRETER
if run_clicked:
    source = st.session_state.php_editor

    if not source.strip():
        st.session_state.php_result = {
            "tokens": [],
            "ast": None,
            "output": "",
            "errors": [
                "The code editor is empty. Write a program before running it."
            ],
        }
        st.session_state.php_result_category = category
    else:
        try:
            raw_result = run_interpreter(category, source)
            st.session_state.php_result = normalize_result(raw_result)
        except Exception as exc:
            st.session_state.php_result = {
                "tokens": [],
                "ast": None,
                "output": "",
                "errors": [f"{type(exc).__name__}: {exc}"],
            }

        st.session_state.php_result_category = category

# CURRENT RESULT
result = st.session_state.get("php_result")
result_category = st.session_state.get("php_result_category")

# INTERPRETER OUTPUT
with st.container(border=True):
    render_html(
        """
        <div class="section-title">Interpreter Output</div>
        <div class="section-description">
            Displays text generated by PRINT and ECHO
            in the order of program execution.
        </div>
        """
    )

    if result is None:
        render_html(
            """
            <div class="output-box output-empty">
                <span class="output-placeholder">
                    Your program output will appear here after execution.
                </span>
            </div>
            """
        )
    else:
        if result_category != category:
            st.info(
                "The selected category has changed. "
                "Run the program again to refresh the result."
            )

        output = result.get("output", "") or ""
        display_output = format_output_for_display(output, width=82)
        safe_output = html.escape(display_output) if display_output else "(No output)"

        render_html(f'<div class="output-box output-content">{safe_output}</div>')

        errors = result.get("errors", []) or []
        if errors:
            st.error("Interpreter / Analysis Error")
            for error in errors:
                st.write(f"• {error}")

# COMPILER ANALYSIS
with st.container(border=True):
    render_html(
        """
        <div class="section-title">Compiler Analysis</div>
        <div class="section-description">
            Inspect the actual token stream and Abstract Syntax Tree
            (AST) generated by the selected interpreter component.
        </div>
        """
    )

    lexical_tab, syntax_tab = st.tabs(
        ["Lexical Analysis", "Syntax Analysis"]
    )

    with lexical_tab:
        if result is None:
            st.caption("Run your program to inspect its lexical tokens.")
        elif result_category != category:
            st.caption(
                "Run the program again to display tokens "
                "for the currently selected category."
            )
        else:
            tokens = result.get("tokens", []) or []
            if tokens:
                if isinstance(tokens, list) and all(
                    isinstance(item, dict) for item in tokens
                ):
                    st.dataframe(
                        tokens,
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.write(tokens)
            else:
                st.caption("No lexical tokens are available for this run.")

    with syntax_tab:
        if result is None:
            st.caption(
                "Run your program to inspect its Abstract Syntax Tree."
            )
        elif result_category != category:
            st.caption(
                "Run the program again to display the AST "
                "for the currently selected category."
            )
        else:
            ast = result.get("ast")
            if ast is not None:
                st.json(ast, expanded=True)
            else:
                st.caption(
                    "The AST is unavailable because parsing "
                    "did not complete successfully."
                )
