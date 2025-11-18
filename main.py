# main.py
# Simple driver program to run the lexer+parser on a user-provided file.
# It reads the source code, invokes the parser, and prints the AST.
# Useful as the entry point when demonstrating or testing the grammar.

from parser import parse
import sys

def main():
    print("AFLL Project: C++-like syntax validation using PLY (Python)")
    print("=" * 60)
    
    # Allow filename as a command-line argument or prompt the user.
    if len(sys.argv) > 1:
        fname = sys.argv[1]
    else:
        fname = input("Enter source file name to parse (e.g., input.cpp): ").strip()
    
    try:
        with open(fname) as f:
            data = f.read()
    except FileNotFoundError:
        print(f"File '{fname}' not found.")
        return
    
    # Parse the file
    ast = parse(data)
    
    if ast:
        print("\n✓ Parsing successful!")
        print("\n--- Generated AST (Abstract Syntax Tree) ---")
        print(ast.pretty_print())
        print("\n" + "=" * 60)
        print("✓ Code is syntactically valid!")
    else:
        print("\n✗ Parsing failed - check syntax errors above")

if __name__ == "__main__":
    main()