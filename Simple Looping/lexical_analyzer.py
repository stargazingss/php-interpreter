import sys
import ply.lex as lex

reserved = {
    'for': 'FOR', 'while': 'WHILE', 'if': 'IF', 'else': 'ELSE',
    'elseif': 'ELSEIF', 'print': 'PRINT', 'echo': 'ECHO',
}

tokens = [
    'OPEN_TAG', 'CLOSE_TAG', 'ID', 'VARIABLE', 'NUMBER', 'STRING',
    'INC', 'DEC', 'EQ', 'NE', 'LE', 'GE', 'LT', 'GT', 'ASSIGN',
    'PLUS', 'MINUS', 'MULTIPLY', 'DIVIDE', 'MODULO', 'CONCAT',
    'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE', 'SEMICOLON',
] + list(reserved.values())

t_ignore = ' \t\r'

t_INC, t_DEC = r'\+\+', r'--'
t_EQ, t_NE, t_LE, t_GE = r'==', r'!=', r'<=', r'>='
t_LT, t_GT, t_ASSIGN = r'<', r'>', r'='
t_PLUS, t_MINUS, t_MULTIPLY = r'\+', r'-', r'\*'
t_DIVIDE, t_MODULO, t_CONCAT = r'/', r'%', r'\.'
t_LPAREN, t_RPAREN = r'\(', r'\)'
t_LBRACE, t_RBRACE = r'\{', r'\}'
t_SEMICOLON = r';'

ESCAPES = {'n': '\n', 't': '\t', '\\': '\\', '"': '"', '$': '$'}


def t_ignore_COMMENT(t):
    r'(//|\#)((?!\?>)[^\n])*|/\*[\s\S]*?\*/'
    t.lexer.lineno += t.value.count('\n')


def t_OPEN_TAG(t):
    r'<\?php'
    return t


def t_CLOSE_TAG(t):
    r'\?>'
    return t


def t_VARIABLE(t):
    r'\$[A-Za-z_]\w*'
    return t


def t_ID(t):
    r'[A-Za-z_]\w*'
    t.type = reserved.get(t.value.lower(), 'ID')
    return t


def t_NUMBER(t):
    r'\d+(\.\d+)?'
    t.value = float(t.value) if '.' in t.value else int(t.value)
    return t


def t_STRING(t):
    r'"(\\[\s\S]|[^"\\])*"'
    t.lexer.lineno += t.value.count('\n')
    body, out, i = t.value[1:-1], [], 0
    while i < len(body):
        if body[i] == '\\' and i + 1 < len(body):
            out.append(ESCAPES.get(body[i + 1], body[i:i + 2]))
            i += 2
        else:
            out.append(body[i])
            i += 1
    t.value = ''.join(out)
    return t


def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)


def t_error(t):
    t.lexer.errors.append(
        f"Lexical error: illegal character {t.value[0]!r} at line {t.lineno}")
    t.lexer.skip(1)


def tokenize(source):
    lexer = lex.lex()
    lexer.errors = []
    lexer.input(source)
    return list(lexer), lexer.errors


SAMPLE = r'''<?php
$total = 0;
for ($i = 1; $i <= 5; $i++) {
    if ($i % 2 == 0) {
        echo $i . " is even\n";
    } else {
        echo $i . " is odd\n";
    }
    $total = $total + $i;
}
$n = 3;
while ($n > 0) {
    echo "Countdown " . $n . "\n";
    $n--;
}
echo "Total is " . $total . "\n";
?>
'''


def read_source():
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            return f.read()
    return SAMPLE


def print_tokens(token_list):
    print(f"{'LINE':<6}{'TOKEN TYPE':<14}VALUE")
    print('-' * 40)
    for tok in token_list:
        print(f"{tok.lineno:<6}{tok.type:<14}{tok.value!r}")


if __name__ == '__main__':
    found, errors = tokenize(read_source())
    print_tokens(found)
    print('\n'.join(errors))
