# PHP Interpreter

A PHP-like interpreter developed using Python and PLY (Python Lex-Yacc). This project aims to implement the fundamental processes of a programming language interpreter, including lexical analysis, syntax analysis, and code execution.

## Project Overview

This project focuses on developing an interpreter for selected PHP programming language constructs. It processes PHP-like source code through three main stages:

- **Lexical Analysis:** Converts source code into a sequence of tokens.
- **Syntax Analysis:** Analyzes the structure of the tokens based on predefined grammar rules and generates an Abstract Syntax Tree (AST).
- **Interpretation:** Executes the generated syntax tree to produce the program output.

The project covers several programming constructs, including:

- Simple Statement
- Simple Arithmetic Expression
- Simple Conditional IF with Block
- Simple Looping with Conditional IF Block

### Streamlit modes

The Streamlit interface provides the four assignment categories.

This is an educational PHP-like subset interpreter, not a complete PHP runtime. Programs must use constructs supported by the selected PLY grammar.

## Technologies

- **Python**: Main programming language.
- **PLY (Python Lex-Yacc)**: Used to implement lexical and syntax analysis.
- **Streamlit**: Used to develop the web-based user interface.

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-folder>
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

Run the application using:

```bash
streamlit run app.py
```

## Project Status

The Streamlit interface integrates the four existing PLY components and provides a combined-subset execution mode. The project remains an educational PHP-like interpreter rather than a full PHP implementation.