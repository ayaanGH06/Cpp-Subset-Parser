# lexer.py
# PLY (Python Lex-Yacc) lexer for a small C++-like language subset.
# This file defines tokens (identifiers, numbers, operators, keywords)
# and the rules to convert raw source text into a stream of tokens
# that the parser can consume.

import ply.lex as lex

# --------------------- Token list ---------------------------------
# tokens is the complete list of token names the lexer can produce.
tokens = (
    'ID', 'NUMBER', 'STRING',
    'PLUS','MINUS','TIMES','DIVIDE','MOD',
    'EQ','NE','LT','GT','LE','GE',
    'ASSIGN',
    'LPAREN','RPAREN','LBRACE','RBRACE',
    'SEMI','COMMA',
    'INT','FLOAT','CHAR','VOID',
    'IF','ELSE','FOR','WHILE','RETURN',
    'COUT','CIN','STREAMOP'
)

# --------------------- Reserved keywords --------------------------
# Map language keywords to token names. When an identifier matches one
# of these, the lexer will return the keyword token instead of ID.
reserved = {
    'int': 'INT',
    'float': 'FLOAT',
    'char': 'CHAR',
    'void': 'VOID',
    'if': 'IF',
    'else': 'ELSE',
    'for': 'FOR',
    'while': 'WHILE',
    'return': 'RETURN',
    'cout': 'COUT',
    'cin': 'CIN'
}

# --------------------- Simple token regex -------------------------
# For simple, fixed character tokens we can assign regex patterns directly.
t_PLUS    = r'\+'
t_MINUS   = r'-'
t_TIMES   = r'\*'
t_DIVIDE  = r'/'
t_MOD     = r'%'
t_EQ      = r'=='
t_NE      = r'!='
t_LE      = r'<='
t_GE      = r'>='
t_LT      = r'<'
t_GT      = r'>'
t_ASSIGN  = r'='
t_LPAREN  = r'\('
t_RPAREN  = r'\)'
t_LBRACE  = r'\{'
t_RBRACE  = r'\}'
t_SEMI    = r';'
t_COMMA   = r','
# STREAMOP is used so we can match stream operators in IO expressions
t_STREAMOP = r'<<|>>'

# Strings: a simple double-quoted string rule (handles escaped chars minimally)
t_STRING = r'\"([^\\\n]|(\\.))*?\"'

# Characters the lexer should ignore (whitespace)
t_ignore = ' \t\r'

# --------------------- Complex token functions --------------------
# NOTE: The order matters! Functions defined first have higher priority.
# Preprocessor lines must be matched before other patterns.

def t_preprocessor(t):
    r'\#.*'
    # Match a line starting with '#' (e.g., #include <iostream>) and ignore it.
    pass

def t_comment(t):
    r'(/\*(.|\n)*?\*/)|(//.*)' 
    # Skip C++-style single-line and C-style multi-line comments.
    pass

def t_NUMBER(t):
    r'\d+(\.\d+)?'
    # Match integers and floating-point numbers.
    if '.' in t.value:
        t.value = float(t.value)
    else:
        t.value = int(t.value)
    return t

def t_ID(t):
    r'[A-Za-z_][A-Za-z0-9_]*'
    # Match identifiers and map to reserved keywords where applicable.
    t.type = reserved.get(t.value, 'ID')  # if it's a keyword, change the token type
    return t

def t_newline(t):
    r'\n+'
    # Track line numbers for better error messages.
    t.lexer.lineno += t.value.count("\n")

def t_error(t):
    # Error handler: report illegal characters and skip them.
    print(f"Illegal character {t.value[0]!r} at line {t.lexer.lineno}")
    t.lexer.skip(1)

def build_lexer(**kwargs):
    # Public function to create and return a lexer instance.
    return lex.lex(**kwargs)