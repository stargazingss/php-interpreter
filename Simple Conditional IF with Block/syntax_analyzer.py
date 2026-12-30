import json
import sys
import ply.yacc as yacc
from lexical_analyzer import tokens as lexer_tokens, tokenize, read_source

tokens = [name for name in lexer_tokens if name != 'ID']

def p_program(p):
    '''program : OPEN_TAG statements
               | OPEN_TAG statements CLOSE_TAG'''
    p[0] = {'type': 'Program', 'body': p[2]}

def p_statements(p):
    '''statements : statements statement
                  | empty'''
    p[0] = p[1] + [p[2]] if len(p) == 3 else []

def p_statement_assign(p):
    'statement : VARIABLE ASSIGN expression SEMICOLON'
    p[0] = {
        'type': 'Assignment',
        'line': p.lineno(1),
        'name': p[1],
        'value': p[3],
    }

def p_statement_print(p):
    '''statement : PRINT expression SEMICOLON
                 | ECHO expression SEMICOLON'''
    p[0] = {
        'type': p.slice[1].type.title(),
        'line': p.lineno(1),
        'value': p[2],
    }

def p_statement_if(p):
    '''statement : IF LPAREN condition RPAREN LBRACE statements RBRACE
                 | IF LPAREN condition RPAREN LBRACE statements RBRACE ELSE LBRACE statements RBRACE'''
    if len(p) == 8:
        p[0] = {
            'type': 'IfStatement',
            'line': p.lineno(1),
            'condition': p[3],
            'then_body': p[6],
            'else_body': [],
        }
    else:
        p[0] = {
            'type': 'IfStatement',
            'line': p.lineno(1),
            'condition': p[3],
            'then_body': p[6],
            'else_body': p[10],
        }

def p_condition(p):
    'condition : expression GREATER expression'
    p[0] = {
        'type': 'Comparison',
        'operator': p[2],
        'left': p[1],
        'right': p[3],
    }

def p_expression_concat(p):
    'expression : expression CONCAT expression'
    p[0] = {
        'type': 'Concat',
        'left': p[1],
        'right': p[3],
    }

def p_expression_number(p):
    'expression : NUMBER'
    p[0] = {'type': 'Number', 'value': p[1]}

def p_expression_string(p):
    'expression : STRING'
    p[0] = {'type': 'String', 'value': p[1]}

def p_expression_variable(p):
    'expression : VARIABLE'
    p[0] = {'type': 'Variable', 'name': p[1]}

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

parser = yacc.yacc(module=sys.modules[__name__], debug=False, write_tables=False)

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