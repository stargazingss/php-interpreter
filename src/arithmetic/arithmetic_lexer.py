
# Simple Arithmetic Expression - Lexer

import ply.lex as lex

# Token names yang digunakan oleh lexer
tokens = (
    'PHP_OPEN',
    'PHP_CLOSE',
    'VARIABLE',
    'NUMBER',
    'STRING',
    'PRINT',
    'ECHO',
    'ASSIGN',
    'PLUS',
    'MINUS',
    'MULTIPLY',
    'DIVIDE',
    'CONCAT',
    'LPAREN',
    'RPAREN',
    'SEMICOLON',
)

# PHP opening dan closing tags
def t_PHP_OPEN(t):
    r'<\?php'
    return t

def t_PHP_CLOSE(t):
    r'\?>'
    return t

# PHP variables seperti $num1 dan $sum
def t_VARIABLE(t):
    r'\$[a-zA-Z_][a-zA-Z0-9_]*'
    return t

# Integer dan decimal
def t_NUMBER(t):
    r'\d+(\.\d+)?'
    if '.' in t.value:
        t.value = float(t.value)
    else:
        t.value = int(t.value)
    return t

# Double-quoted strings termasuk spasi dan escape character (\n)
def t_STRING(t):
    r'"([^"\\]|\\.)*"'
    return t

# Keywords (case-insensitive)
def t_PRINT(t):
    r'(?i:PRINT)\b'
    return t

def t_ECHO(t):
    r'(?i:ECHO)\b'
    return t

# Operators dan punctuation
t_ASSIGN = r'='
t_PLUS = r'\+'
t_MINUS = r'-'
t_MULTIPLY = r'\*'
t_DIVIDE = r'/'
t_CONCAT = r'\.'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_SEMICOLON = r';'

# Mengabaikan spasi, tab, dan carriage return
t_ignore = ' \t\r'

# Track banyaknya baris
def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

# Print invalid characters
def t_error(t):
    raise SyntaxError(
        f"Illegal character '{t.value[0]}' at line {t.lineno}"
    )

# Build lexer
lexer = lex.lex()
