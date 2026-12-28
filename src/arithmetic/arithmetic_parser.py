
# Simple Arithmetic Expression - Parser

import ply.yacc as yacc
from src.arithmetic.arithmetic_lexer import tokens

# Aturan prioritas operator
precedence = (
    ('left', 'CONCAT'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'MULTIPLY', 'DIVIDE'),
)

# Simpan hasil parsing
syntax_tree = []

# Program PHP
def p_program(p):
    '''program : PHP_OPEN statements PHP_CLOSE
               | PHP_OPEN statements
               | statements'''
    p[0] = p[2] if len(p) == 4 or len(p) == 3 else p[1]

# Kumpulan statement
def p_statements_multiple(p):
    'statements : statements statement'
    p[0] = p[1] + [p[2]]

def p_statements_single(p):
    'statements : statement'
    p[0] = [p[1]]

# Assignment statement
def p_statement_assign(p):
    'statement : VARIABLE ASSIGN expression SEMICOLON'
    p[0] = ('assign', p[1], p[3])

# Print statement
def p_statement_print(p):
    '''statement : PRINT expression SEMICOLON
                 | ECHO expression SEMICOLON'''
    p[0] = ('print', p[2])

# Arithmetic expression
def p_expression_number(p):
    'expression : NUMBER'
    p[0] = ('number', p[1])

def p_expression_variable(p):
    'expression : VARIABLE'
    p[0] = ('variable', p[1])

def p_expression_string(p):
    'expression : STRING'
    p[0] = ('string', p[1])

def p_expression_binary(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression MULTIPLY expression
                  | expression DIVIDE expression
                  | expression CONCAT expression'''
    p[0] = ('binary', p[2], p[1], p[3])

def p_expression_group(p):
    'expression : LPAREN expression RPAREN'
    p[0] = p[2]

# Menangani syntax error
def p_error(p):
    if p:
        raise SyntaxError(
            f"Syntax error at '{p.value}' on line {p.lineno}"
        )
    else:
        raise SyntaxError("Syntax error at end of input")

# Build parser
parser = yacc.yacc()

# Fungsi untuk melakukan parsing
def parse(source_code):
    global syntax_tree
    syntax_tree = parser.parse(source_code)
    return syntax_tree
