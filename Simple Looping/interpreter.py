import math
import operator

from lexical_analyzer import tokenize, read_source, print_tokens
from syntax_analyzer import parse, print_ast

MAX_ITERATIONS = 10000

COMPARE = {'==': operator.eq, '!=': operator.ne, '<': operator.lt,
           '<=': operator.le, '>': operator.gt, '>=': operator.ge}
MATH = {'+': operator.add, '-': operator.sub, '*': operator.mul}


def to_string(value):
    if isinstance(value, bool):
        return '1' if value else ''
    if isinstance(value, float):
        return format(value, '.14g')
    return str(value)


def to_number(value):
    if isinstance(value, str):
        try:
            return float(value) if '.' in value else int(value)
        except ValueError:
            raise ValueError(f"Runtime error: {value!r} is not a number")
    return int(value) if isinstance(value, bool) else value


def get_variable(name, env):
    if name not in env:
        raise NameError(f"Runtime error: undefined variable {name}")
    return env[name]


def eval_expr(node, env):
    if node['type'] == 'Literal':
        return node['value']
    if node['type'] == 'Variable':
        return get_variable(node['name'], env)

    op = node['operator']
    left = eval_expr(node['left'], env)
    right = eval_expr(node['right'], env)

    if op == '.':
        return to_string(left) + to_string(right)
    if op in ('==', '!=') and isinstance(left, str) and isinstance(right, str):
        try:
            left, right = to_number(left), to_number(right)
        except ValueError:
            pass
        return COMPARE[op](left, right)

    left, right = to_number(left), to_number(right)
    if op in COMPARE:
        return COMPARE[op](left, right)
    if op in MATH:
        return MATH[op](left, right)
    if op == '%':
        left, right = int(left), int(right)
    if right == 0:
        raise ValueError("Runtime error: division by zero")
    if op == '%':
        return int(math.fmod(left, right))
    result = left / right
    return int(result) if result.is_integer() else result


def exec_statements(statements, env, output):
    for stmt in statements:
        exec_statement(stmt, env, output)


def exec_statement(stmt, env, output):
    kind = stmt['type']
    if kind == 'Assignment':
        env[stmt['name']] = eval_expr(stmt['value'], env)
    elif kind == 'Step':
        change = 1 if stmt['operator'] == '++' else -1
        env[stmt['name']] = to_number(get_variable(stmt['name'], env)) + change
    elif kind == 'Print':
        output.append(to_string(eval_expr(stmt['value'], env)))
    elif kind == 'If':
        branch = 'then_body' if eval_expr(stmt['condition'], env) else 'else_body'
        exec_statements(stmt[branch], env, output)
    elif kind in ('For', 'While'):
        if kind == 'For':
            exec_statement(stmt['init'], env, output)
        count = 0
        while eval_expr(stmt['condition'], env):
            count += 1
            if count > MAX_ITERATIONS:
                raise ValueError(
                    f"Runtime error: loop at line {stmt['line']} exceeded "
                    f"{MAX_ITERATIONS} iterations")
            exec_statements(stmt['body'], env, output)
            if kind == 'For':
                exec_statement(stmt['update'], env, output)


def run(source):
    result = {'tokens': [], 'ast': None, 'output': '', 'errors': []}
    token_list, errors = tokenize(source)
    result['tokens'] = [
        {'line': t.lineno, 'type': t.type, 'value': t.value} for t in token_list]
    if errors:
        result['errors'] = errors
        return result

    output = []
    try:
        result['ast'] = parse(token_list)
        exec_statements(result['ast']['body'], {}, output)
    except (SyntaxError, NameError, ValueError) as e:
        result['errors'] = [str(e)]
    result['output'] = ''.join(output)
    return result


def main():
    source = read_source()
    print("SOURCE:")
    print(source)
    result = run(source)

    print("=== 1. LEXICAL ANALYSIS ===")
    print_tokens(tokenize(source)[0])
    if result['ast']:
        print("\n=== 2. SYNTAX ANALYSIS ===")
        print_ast(result['ast'])
    if result['output']:
        print("\n=== 3. INTERPRETER OUTPUT ===")
        print(result['output'])
    if result['errors']:
        print("\n=== ERROR ===")
        print('\n'.join(result['errors']))


if __name__ == '__main__':
    main()
