# parser.py
# PLY-based parser for the small C++-like subset. This file contains grammar
# rules (in BNF-like form) and actions that build a simple AST (abstract syntax tree).
# The AST nodes are minimal and intended for syntax validation and demonstration.

import ply.yacc as yacc
from lexer import tokens, build_lexer
import sys

# Suppress PLY's parser.out and shift/reduce conflict warnings
import logging
logging.basicConfig(level=logging.CRITICAL)

# A simple Node class to hold AST nodes. It stores the node type, children and an optional leaf value.
class Node:
    def __init__(self, nodetype, children=None, leaf=None):
        self.nodetype = nodetype
        self.children = children or []
        self.leaf = leaf
    
    def __repr__(self):
        return f"Node({self.nodetype}, {self.leaf}, {self.children})"
    
    def pretty_print(self, indent=0):
        """Pretty print the AST tree structure"""
        prefix = "  " * indent
        
        # Handle leaf nodes (nodes with values but no children of interest)
        if self.nodetype in ['number', 'string', 'id']:
            return f"{prefix}{self.nodetype}: {self.leaf}"
        
        # Handle nodes with meaningful structure
        result = f"{prefix}{self.nodetype}"
        if self.leaf:
            result += f" ({self.leaf})"
        
        # Print children recursively
        if self.children:
            for child in self.children:
                if child is None:
                    continue
                elif isinstance(child, Node):
                    result += "\n" + child.pretty_print(indent + 1)
                elif isinstance(child, list):
                    for item in child:
                        if isinstance(item, Node):
                            result += "\n" + item.pretty_print(indent + 1)
                        elif isinstance(item, tuple):
                            # Handle parameter/declaration tuples
                            result += f"\n{prefix}  {item[0]} {item[1]}"
                            if len(item) > 2 and item[2]:
                                result += " = " + (item[2].pretty_print(0) if isinstance(item[2], Node) else str(item[2]))
                else:
                    result += f"\n{prefix}  {child}"
        
        return result

# --------------------- Operator precedence ------------------------
# This helps resolve parsing ambiguities between operators (e.g., + vs *)
precedence = (
    ('left', 'EQ', 'NE'),
    ('left', 'LT', 'GT', 'LE', 'GE'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE', 'MOD'),
    ('right', 'UMINUS'),
)

# --------------------- Grammar rules --------------------------------
# program -> list of external definitions (functions or global declarations)
def p_program(p):
    "program : external_list"
    p[0] = Node('program', p[1])

# external_list handles zero or more external definitions
def p_external_list(p):
    """external_list : external_list external
                     | external
                     | empty"""
    if len(p) == 3 and isinstance(p[1], list):
        p[0] = p[1] + [p[2]]
    elif len(p) == 2 and p[1] is None:
        p[0] = []
    else:
        p[0] = [p[1]]

# external can be either a function definition or a variable declaration
def p_external(p):
    """
    external : function_definition
             | declaration
    """
    p[0] = p[1]


# function_definition: return type, name, parameter list, and body
def p_function_definition(p):
    "function_definition : type ID LPAREN param_list RPAREN compound_stmt"
    p[0] = Node('function_def', [p[1], p[4], p[6]], p[2])

# param_list: zero or more parameters
def p_param_list(p):
    """param_list : non_empty_param_list
                  | empty"""
    p[0] = p[1] if p[1] is not None else []

def p_non_empty_param_list(p):
    """non_empty_param_list : non_empty_param_list COMMA param
                            | param"""
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]

def p_param(p):
    "param : type ID"
    p[0] = (p[1], p[2])

# basic types (int, float, char, void)
def p_type(p):
    """
    type : INT
         | FLOAT
         | CHAR
         | VOID
    """
    p[0] = p[1]


# declarations: type followed by declarators and a semicolon
def p_declaration(p):
    """declaration : type init_declarator_list SEMI"""
    p[0] = Node('declaration', p[2], p[1])

def p_init_declarator_list(p):
    """init_declarator_list : init_declarator_list COMMA init_declarator
                            | init_declarator"""
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[1]]

def p_init_declarator(p):
    """init_declarator : ID
                       | ID ASSIGN expression"""
    if len(p) == 2:
        p[0] = (p[1], None)
    else:
        p[0] = (p[1], p[3])

# compound statements: blocks enclosed in braces { ... }
def p_compound_stmt(p):
    "compound_stmt : LBRACE stmt_list RBRACE"
    p[0] = Node('compound', p[2])

def p_stmt_list(p):
    """stmt_list : stmt_list stmt
                 | empty"""
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = []

# a statement can be many different things; include the ones requested
def p_stmt(p):
    """stmt : declaration
            | expression_stmt
            | compound_stmt
            | if_stmt
            | for_stmt
            | while_stmt
            | return_stmt
            | io_stmt"""
    p[0] = p[1]

def p_expression_stmt(p):
    "expression_stmt : expression SEMI"
    p[0] = p[1]

# if and if-else. Note: we keep grammar simple and clear for demonstration.
def p_if_stmt(p):
    """if_stmt : IF LPAREN expression RPAREN stmt %prec UMINUS
               | IF LPAREN expression RPAREN stmt ELSE stmt"""
    if len(p) == 6:
        p[0] = Node('if', [p[3], p[5]])
    else:
        p[0] = Node('ifelse', [p[3], p[5], p[7]])

# for loop: initialization; condition; iteration; body
def p_for_stmt(p):
    "for_stmt : FOR LPAREN for_init SEMI for_cond SEMI for_iter RPAREN stmt"
    p[0] = Node('for', [p[3], p[5], p[7], p[9]])

def p_for_init(p):
    """for_init : declaration
                | expression
                | empty"""
    p[0] = p[1]

def p_for_cond(p):
    """for_cond : expression
                | empty"""
    p[0] = p[1]

def p_for_iter(p):
    """for_iter : expression
                | empty"""
    p[0] = p[1]

def p_while_stmt(p):
    "while_stmt : WHILE LPAREN expression RPAREN stmt"
    p[0] = Node('while', [p[3], p[5]])

def p_return_stmt(p):
    "return_stmt : RETURN expression SEMI"
    p[0] = Node('return', [p[2]])

# IO statements: support chained stream operations
def p_io_stmt(p):
    """io_stmt : COUT stream_output_list SEMI
               | CIN stream_input_list SEMI"""
    if p[1] == 'cout':
        p[0] = Node('cout', p[2])
    else:
        p[0] = Node('cin', p[2])

def p_stream_output_list(p):
    """stream_output_list : stream_output_list STREAMOP stream_output_item
                          | STREAMOP stream_output_item"""
    if len(p) == 4:
        p[0] = p[1] + [p[3]]
    else:
        p[0] = [p[2]]

def p_stream_output_item(p):
    """stream_output_item : expression
                          | STRING"""
    if isinstance(p[1], str) and p[1].startswith('"'):
        p[0] = Node('string', [], p[1])
    else:
        p[0] = p[1]

def p_stream_input_list(p):
    """stream_input_list : stream_input_list STREAMOP ID
                         | STREAMOP ID"""
    if len(p) == 4:
        p[0] = p[1] + [Node('id', [], p[3])]
    else:
        p[0] = [Node('id', [], p[2])]

# expressions: assignment or simpler expressions
def p_expression(p):
    """expression : assignment
                  | simple_expr"""
    p[0] = p[1]

def p_assignment(p):
    "assignment : ID ASSIGN expression"
    p[0] = Node('assign', [p[3]], p[1])

# binary operations (left recursive form). For clarity we keep the pattern repeated.
def p_simple_expr_binop(p):
    """simple_expr : simple_expr PLUS simple_expr
                   | simple_expr MINUS simple_expr
                   | simple_expr TIMES simple_expr
                   | simple_expr DIVIDE simple_expr
                   | simple_expr MOD simple_expr
                   | simple_expr LT simple_expr
                   | simple_expr GT simple_expr
                   | simple_expr LE simple_expr
                   | simple_expr GE simple_expr
                   | simple_expr EQ simple_expr
                   | simple_expr NE simple_expr"""
    p[0] = Node('binop', [p[1], p[3]], p[2])

def p_simple_expr_paren(p):
    "simple_expr : LPAREN expression RPAREN"
    p[0] = p[2]

def p_simple_expr_number(p):
    "simple_expr : NUMBER"
    p[0] = Node('number', [], p[1])

def p_simple_expr_id(p):
    "simple_expr : ID"
    p[0] = Node('id', [], p[1])

def p_empty(p):
    "empty :"
    pass

def p_error(p):
    # Clear, friendly error messages for syntax errors.
    if p:
        print(f"Syntax error at token {p.type!r}, value {p.value!r}, line {getattr(p, 'lineno', '?')}")
    else:
        print("Syntax error at EOF")

# Build lexer and parser instances for external use
lexer = build_lexer()
parser = yacc.yacc(debug=False, write_tables=False)

def parse(data):
    "Parse source text and return the generated AST or None on error."
    return parser.parse(data, lexer=lexer)