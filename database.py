import re

keywordstack = []
funcstack = []
metafuncstack = []
varstac = []
varname_stack = []
uses = []
statementstack = []
mods = []
modnames = []
SOME_RE = r"^(?P<a1>\"(?:[^\"\\]|\\.)+\"|'(?:[^'\\]|\\.)+'),(?P<a2>\"(?:[^\"\\]|\\.)+\"|'(?:[^'\\]|\\.)+')$"




# =========================================
# Compiler definitions and keyword tables
# =========================================
# These tables define the language’s reserved words and built-ins.
# They are used by the lexer and parser to recognize special syntax.


KEYWORDS = {
    "not",    "continue",  "break",  "var",
    "const",  "func",      "class",  "in",     
    "and",    "or",        "extends"
}


STATEMENT_KEYWORDS = {
    "if",     "elif",   "for",
    "while",  "match",  "case",
}


BUILTIN_FUNCTIONS = {
    "l": "r",  # placeholder; later I will add more built-in functions here.
}


SPECIAL_RUNE_TYPES = {
    "Str",    "Int",     "Float",  "Large",  
    "Array",   "Dict",    "Bool",   "Node",   
    "Textr",  "Tensor",  "Textr3d"
}




# =========================================
# Token classes
# =========================================
# Each token acts as a small node in the parsed source tree.
class KeywordToken:
    def __init__(self):
        self.name = ""
        self.body = []
        self.props = []
        self.parent = None
        self.line = 0
        self.word = 0
        self.data = []


class PropertyToken:
    def __init__(self):
        self.parent = None
        self.line = 0
        self.word = 0
        self.val = None
        self.type = None
        self.name = None
        self.data = []


class FunctionToken:
    def __init__(self):
        self.name = ""
        self.args = []
        self.params = []
        self.line = 0
        self.word = 0
        self.data = []
        self.parent = None     
        self.body = []    
        self.metatype = "function definition"
        self.acesses = []
        self.calls = 0
        self.returnType = []
        self.overload = []        


class VariableToken:
    def __init__(self):
        self.name = ""
        self.line = 0
        self.word = 0
        self.data = []
        self.metatype = []
        self.calltype = "variable declaration"
        self.type = []
        self.value = []
        self.parent = None
        self.acesses = []


class Statement:
    def __init__(self):
        self.name = ""
        self.line = 0
        self.word = 0
        self.data = []
        self.parent = None
        self.condition = []
        self.body = []


class Block:
    def __init__(self, line, word):
        self.name = "anonymous block"
        self.body = []
        self.line = 0
        self.word = 0
        self.data = []
        self.parent = None


class class_:
    def __init__(self):
        self.name = ""
        self.line = 0
        self.word = 0
        self.parent = []
        self.data  = []
        self.acesses = []
        self.funcs = []
        self.vars = []
        self.body = []
        self.decorators = []
        self.template_data = []
        self.template_form = []

class literal:
    def __init__(self):
        self.type = "" 
        self.val = []
