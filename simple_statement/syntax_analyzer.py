# Simple Statement - PHP Script (Syntax Analyzer)

import json
import ply.yacc as yacc
from lexical_analyzer import tokens as lexer_tokens, tokenize, read_source

tokens = [name for name in lexer_tokens if name != 'ID']

def p_program(p):
    '''program : OPEN_TAG statements
               | OPEN_TAG statements CLOSE_TAG
               | OPEN_TAG statements statement CLOSE_TAG'''
    body = p[2] + [p[3]] if len(p) == 5 else p[2]
    p[0] = {'type': 'Program', 'body': body}

def p_statements(p):
    '''statements : statements statement SEMICOLON
                  | empty'''
    p[0] = p[1] + [p[2]] if len(p) == 4 else []

def p_statement(p):
    '''statement : PRINT STRING
                 | ECHO STRING'''
    p[0] = {'type': p.slice[1].type.title(), 'line': p.lineno(1), 'value': p[2]}

def p_empty(p):
    'empty :'

def p_error(t):
    if t is None:
        raise SyntaxError("Syntax error: unexpected end of file")
    raise SyntaxError(
        f"Syntax error: unexpected {t.type} {t.value!r} at line {t.lineno}")

class TokenStream:
    def __init__(self, token_list):
        self.iterator = iter(token_list)

    def token(self):
        return next(self.iterator, None)

parser = yacc.yacc(debug=False, write_tables=False)

def parse(token_list):
    return parser.parse(lexer=TokenStream(token_list))

def print_ast(ast):
    print(json.dumps(ast, indent=2))

def main():
    token_list, errors = tokenize(read_source())
    if errors:
        print('\n'.join(errors))
        return
    try:
        ast = parse(token_list)
    except SyntaxError as e:
        print(e)
        return
    print("ABSTRACT SYNTAX TREE:")
    print_ast(ast)

if __name__ == '__main__':
    main()
