import json
import sys
import ply.yacc as yacc
from lexical_analyzer import tokens as lexer_tokens, tokenize, read_source

tokens = [name for name in lexer_tokens if name != 'ID']

precedence = (
    ('nonassoc', 'EQ', 'NE'),
    ('nonassoc', 'LT', 'LE', 'GT', 'GE'),
    ('left', 'PLUS', 'MINUS', 'CONCAT'),
    ('left', 'MULTIPLY', 'DIVIDE', 'MODULO'),
    ('right', 'UMINUS'),
)


def p_program(p):
    '''program : OPEN_TAG statements
               | OPEN_TAG statements CLOSE_TAG'''
    p[0] = {'type': 'Program', 'body': p[2]}


def p_statements(p):
    '''statements : statements statement
                  | empty'''
    p[0] = p[1] + [p[2]] if len(p) == 3 else []


def p_statement_simple(p):
    'statement : simple SEMICOLON'
    p[0] = p[1]


def p_simple_assign(p):
    'simple : VARIABLE ASSIGN expression'
    p[0] = {'type': 'Assignment', 'name': p[1], 'value': p[3]}


def p_simple_step(p):
    '''simple : VARIABLE INC
              | VARIABLE DEC'''
    p[0] = {'type': 'Step', 'name': p[1], 'operator': p[2]}


def p_statement_print(p):
    '''statement : PRINT expression SEMICOLON
                 | ECHO expression SEMICOLON'''
    p[0] = {'type': 'Print', 'value': p[2]}


def p_block(p):
    'block : LBRACE statements RBRACE'
    p[0] = p[2]


def p_statement_for(p):
    'statement : FOR LPAREN simple SEMICOLON expression SEMICOLON simple RPAREN block'
    p[0] = {'type': 'For', 'line': p.lineno(1), 'init': p[3],
            'condition': p[5], 'update': p[7], 'body': p[9]}


def p_statement_while(p):
    'statement : WHILE LPAREN expression RPAREN block'
    p[0] = {'type': 'While', 'line': p.lineno(1),
            'condition': p[3], 'body': p[5]}


def p_statement_if(p):
    'statement : IF if_rest'
    p[0] = p[2]


def p_if_rest(p):
    'if_rest : LPAREN expression RPAREN block else_part'
    p[0] = {'type': 'If', 'condition': p[2],
            'then_body': p[4], 'else_body': p[5]}


def p_else_part(p):
    '''else_part : ELSE block
                 | ELSE IF if_rest
                 | ELSEIF if_rest
                 | empty'''
    if len(p) == 2:
        p[0] = []
    elif len(p) == 4:
        p[0] = [p[3]]
    else:
        p[0] = p[2] if p.slice[1].type == 'ELSE' else [p[2]]


def p_expression_binary(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression MULTIPLY expression
                  | expression DIVIDE expression
                  | expression MODULO expression
                  | expression CONCAT expression
                  | expression EQ expression
                  | expression NE expression
                  | expression LT expression
                  | expression LE expression
                  | expression GT expression
                  | expression GE expression'''
    p[0] = {'type': 'Binary', 'operator': p[2], 'left': p[1], 'right': p[3]}


def p_expression_negative(p):
    'expression : MINUS expression %prec UMINUS'
    p[0] = {'type': 'Binary', 'operator': '-',
            'left': {'type': 'Literal', 'value': 0}, 'right': p[2]}


def p_expression_group(p):
    'expression : LPAREN expression RPAREN'
    p[0] = p[2]


def p_expression_literal(p):
    '''expression : NUMBER
                  | STRING'''
    p[0] = {'type': 'Literal', 'value': p[1]}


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


if __name__ == '__main__':
    found, errors = tokenize(read_source())
    if errors:
        print('\n'.join(errors))
    else:
        try:
            print_ast(parse(found))
        except SyntaxError as e:
            print(e)
