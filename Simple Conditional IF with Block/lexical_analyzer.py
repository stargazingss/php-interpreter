import sys
import ply.lex as lex
from ply.lex import TOKEN

reserved = {
    'if': 'IF',
    'else': 'ELSE',
    'print': 'PRINT',
    'echo': 'ECHO',
}

tokens = [
    'OPEN_TAG',    
    'CLOSE_TAG',    
    'ID',          
    'VARIABLE',     
    'NUMBER',      
    'STRING',       
    'ASSIGN',       
    'GREATER',      
    'LPAREN',       
    'RPAREN',       
    'LBRACE',       
    'RBRACE',       
    'CONCAT',       
    'SEMICOLON',    
] + list(reserved.values())

t_ignore = ' \t\r'

t_ASSIGN = r'='
t_GREATER = r'>'
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_LBRACE = r'\{'
t_RBRACE = r'\}'
t_CONCAT = r'\.'
t_SEMICOLON = r';'

escapes = {
    'n': '\n',
    't': '\t',
    '\\': '\\',
    '"': '"',
}

@TOKEN(r'//(?:(?!\?>)[^\n])*')
def t_ignore_LINE_COMMENT(t):
    pass

@TOKEN(r'<\?php')
def t_OPEN_TAG(t):
    return t

@TOKEN(r'\?>')
def t_CLOSE_TAG(t):
    return t

@TOKEN(r'\$[A-Za-z_][A-Za-z0-9_]*')
def t_VARIABLE(t):
    return t

@TOKEN(r'[A-Za-z_][A-Za-z0-9_]*')
def t_ID(t):
    t.type = reserved.get(t.value.lower(), 'ID')
    return t

@TOKEN(r'\d+')
def t_NUMBER(t):
    t.value = int(t.value)
    return t

@TOKEN(r'"(?:[^"\\]|\\[\s\S])*"')
def t_STRING(t):
    body = t.value[1:-1]
    out = []
    i = 0
    while i < len(body):
        ch = body[i]
        if ch == '\\' and i + 1 < len(body):
            nxt = body[i + 1]
            if nxt in escapes:
                out.append(escapes[nxt])
            else:
                out.append(ch + nxt)
            i += 2
        else:
            out.append(ch)
            i += 1
    t.lexer.lineno += t.value.count('\n')
    t.value = ''.join(out)
    return t

@TOKEN(r'\n+')
def t_newline(t):
    t.lexer.lineno += len(t.value)

def t_error(t):
    t.lexer.errors.append(
        f"Lexical error: illegal character {t.value[0]!r} at line {t.lineno}")
    t.lexer.skip(1)

def build_lexer():
    return lex.lex()

def tokenize(source):
    lexer = build_lexer()
    lexer.errors = []
    lexer.input(source)
    return list(lexer), lexer.errors

SAMPLE = '''
<?php //php 7.2.24
$num1 = 10;
$num2 = 20;
IF ($num1 > $num2) {
    $bignum = $num1;
    PRINT "Big Number is " . $bignum;
}
ELSE {
    $bignum = $num2;
    PRINT "Big Number is " . $bignum;
}
?>
'''

def read_source():
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            return f.read()
    return SAMPLE

def print_tokens(tokens):
    print(f"{'LINE':<6}{'TOKEN TYPE':<14}VALUE")
    print('-' * 40)
    for tok in tokens:
        print(f"{tok.lineno:<6}{tok.type:<14}{tok.value!r}")

def main():
    source = read_source()
    print("SOURCE:")
    print(source)
    tokens, errors = tokenize(source)
    print_tokens(tokens)
    for error in errors:
        print(error)

if __name__ == '__main__':
    main()