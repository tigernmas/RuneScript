import copy
import json

from database import (
    KEYWORDS,
    Block,
    FunctionToken,
    KeywordToken,
    PropertyToken,
    Statement,
    VariableToken,
    class_,
    literal,
)

INPUT_TEXT = """

main[
var txt:str = "hello world! //nl// my name is //var:myname//, i am a //format:red, "murderer"//, say your //link:'https:\\/\\/lastwords.com', "last words!"//",
]
"""
I = None

class Parser:
    def __init__(self):
        self.olds = []
        self.op_depth = 0
        self.memory = []
        self.bins = [self.memory]
        self.decors = []
        self.flags = ["NORM"]
        self.flag_adjacent_data = ""
        self.permanent_FAD = ""
        self.permanent_FAD2 = ""
        self.flags2 = []
        self.perm2list = []
        self.accessations = []
        self.token = None
        self.tokens = []
        self.bin = None
        self.flt = False
        self.op = "mega op"
        self.ops = [self.op]
        self.ref_table = {
            "-ve": -4,
            "."  : -1,
            "*"  : 0, "/"  : 0, 
            "+"  : 1, "-"  : 1,
            ">>" : 2, "<<" : 2,
            "&"  : 3, "|"  : 3, "^"  : 3,
            "!"  : 4,
            ">"  : 5, "<"  : 5, ">=" : 5, "<=" : 5,
            "?"  : -2,
            "??" : -3,
            "=="  : 7, "!=" : 7,
            "not": 8,
            "and": 9,
            "or" : 10,

            "mega op": 1000
        }

    def parse(self, tokens):

        stream = []
        global I

        for i in tokens:

            I = i

            token = i["NAME"]
            seperator = i["SEPERATOR"]

            if seperator == "." and token in compiler.vars:
                self.accessations.append(compiler.vars[token]["token"])
                continue
            elif seperator == "." and token.isdigit():
                self.memory.append(token)
                self.flt = True
                continue
            elif seperator == ".":
                
                print(f"[ERROR]\n line: {i["LINE"]}; column: {i["COLUMN"]}; undefined symbol '{token}'")
                continue
            
            elif not (token in KEYWORDS):

                if self.flt and self.memory[-1].isdigit():
                    token = self.memory.pop() + "." + token
                    self.flt = False

                elif self.flt:
                    self.memory.pop()
                
                elif token[0] in ["'", '"'] and token[0] == token[-1]:
                    a = str(token)
                    token = literal()
                    token.type = "Str"
                    token.val.append(a)
                elif token.isdigit() and not ( "." in token):
                    a = int(token)
                    token = literal()
                    token.type = "Int"
                    token.val.append(a)
                elif token.count(".") == 1 and all(p.isdigit() for p in token.split(".")):
                    a = float(token) 
                    token = literal()
                    token.type = "Flt"
                    token.val.append(a)

                elif token in compiler.vars:
                    a = copy.deepcopy(compiler.vars[token]["token"])
                    a.line = i["LINE"]
                    a.word = i["COLUMN"]

                    if self.accessations:
                        a.acesses = list(self.accessations)
                        self.accessations.clear()

                    if isinstance(a, VariableToken):
                        a.calltype = "variable read-write"

                    elif isinstance(a, FunctionToken):
                        a.metatype = "function call"

                    token = a
         
            if self.flags[-1] == "NORM":
                    
                match seperator:

                    case " ":

                        match token:

                            case "var":

                                self.flags.append("VAR")
                                self.token = VariableToken()
                                self.token.line = i["LINE"]
                                self.token.word = i["COLUMN"]
                                self.tokens.append(self.token)

                            case "if" | "elif" :

                                self.flags.append("CONDITIONAL STATEMENT CONDITION")
                                self.flags2.append(token)
                                self.token = Statement()
                                self.token.name = token
                                self.bin = token.condition
                                self.bins.append(self.bin)

                    case _:

                        print(f"[ERROR]\n line: {i["LINE"]}; column: {i["COLUMN"]}; '{seperator}' is not a keyword")
                                
            elif self.flags[-1] == "CONDITIONAL STATEMENT CONDITION":

                pass
                
            elif self.flags[-1] == "VAR":

                if self.flag_adjacent_data != "no type":

                   self.token.name = token

                match seperator:

                    case ":":

                        if self.flag_adjacent_data != "no type":

                            self.flags[-1] = "VAR TYPE"
                            self.flag_adjacent_data = "no restriction"
                            self.token.data.append([])
                            self.bin = self.token.type
                            self.bins.append(self.bin)
                            compiler.vars[token]={
                                "type"  : "var",
                                "token" : self.token
                            }

                    case "," | "]" | "}":

                        self.flags.pop()
                        stream.append(self.token)
                        self.token = None
                        a = KeywordToken()
                        a.name = seperator
                        a.line = i["LINE"]
                        a.word = i["COLUMN"]
                        stream.append(a)
                        
                    case _:

                        print(f"[ERROR]\n line: {i["LINE"]}; column: {i["COLUMN"]}; unnexpected operator: {seperator}")

            elif self.flags[-1] == "VAR TYPE":

                match token:

                    case "=":

                        self.flags[-1] = "VAR VALUE"
                        self.bin = self.token.value
                        self.bins.pop()
                        self.bins.append(self.bin)

                    case "," | "]" | "}":
                        
                        self.flags.pop()
                        stream.append(self.token)
                        self.token = None
                        a = KeywordToken()
                        a.name = seperator
                        a.line = i["LINE"]
                        a.word = i["COLUMN"]
                        stream.append(a)

                match seperator:

                    case "=":

                        self.bin.append(token)
                        self.flags[-1] = "VAR VALUE"
                        self.bin = self.token.value
                        self.bins.pop()
                        self.bins.append(self.bin)

                    case "," | "]" | "}":
                        
                        self.flags.pop()
                        self.bin.append(token)
                        stream.append(self.token)
                        self.token = None
                        a = KeywordToken()
                        a.name = seperator
                        a.line = i["LINE"]
                        a.word = i["COLUMN"]
                        stream.append(a)

                    case "<":

                        self.flags.append("VAR VALUE")
                        self.bin.append(token)
                        self.flag_adjacent_data = "templated"
                        self.permanent_FAD2 = "TEMPLATE"
                        self.bin = token.template_data
                        self.bins.append(self.bin)
                        a = literal()
                        self.bin.append(a)
                        self.bin = a.val
                        self.bins.append(self.bin)
                        self.olds.append(int(self.op_depth))
                        self.op = "mega op"
                        self.ops.append(self.op)
                        self.op_depth += 1
                        self.olds.append(int(self.op_depth))

                    case _:

                        
                        print(f"[ERROR]\n line: {i["LINE"]}; column: {i["COLUMN"]}; unnexpected operator: {seperator}")


            elif self.flags[-1] == "VAR VALUE":

                if token == "[" or seperator == "[":

                    self.permanent_FAD2 = "in list"
                    self.perm2list.append(self.permanent_FAD2) 
                    a = literal()
                    a.type = "Array"
                    self.bin.append(a)
                    self.bins.pop()
                    self.bin = self.bins[-1]
                    self.bin = a.val
                    self.bins.append(self.bin)
                    b = literal()
                    self.bin.append(b)
                    self.bin = b.val
                    self.bins.append(self.bin)
                    self.olds.append(int(self.op_depth))
                    self.op = "mega op"
                    self.ops.append(self.op)
                    self.op_depth += 1
                    self.olds.append(int(self.op_depth))
                    continue

                if token == "(":

                    self.permanent_FAD2 = "brackets"
                    self.perm2list.append(self.permanent_FAD2)
                    a = literal()
                    self.bin.append(a)
                    self.bin = a.val
                    self.bins.append(self.bin)
                    self.olds.append(self.op_depth)
                    self.op = "mega op"
                    self.ops.append(self.op)
                    self.op_depth += 1
                    continue

                if self.permanent_FAD2 == "brackets":

                    match token:

                        case ")":

                            self.bins.pop()
                            self.bin = self.bins[-1]
                            self.op_helper("clear", None)
                            continue

                    match seperator:

                        case ")":

                            self.bin.append(token)
                            self.bins.pop()
                            self.bin = self.bins[-1]
                            self.op_helper("clear", None)
                            continue

                elif self.permanent_FAD2 == "in list":

                    match token:

                        case ",":

                            if self.flag_adjacent_data == "keyvaldict":

                                self.bins.pop()
                                self.bin = self.bins[-1]
                                # more is to be done. dictionary is not supported
                                continue

                            else:
                                a = literal()
                                self.bin.append(token)
                                self.bin = a.val
                                self.bins.pop()
                                self.bins[-1].append(a)
                                self.bins.append(self.bin)
                                self.op_helper("clear", None)
                                self.olds.append(int(self.op_depth))

                        case "]":

                            self.bins.pop()
                            self.bins.pop()
                            self.bin = self.bins[-1]
                            self.flag_adjacent_data = "right after array"
                            self.perm2list.pop()
                            self.permanent_FAD2 = self.perm2list[-1] if len(self.perm2list) > 0 else ""
                            self.op_helper("clear", None)
                            self.op_helper("clear", None)
                            continue

                    match seperator:

                        case ",":

                            if self.flag_adjacent_data == "keyvaldict":

                                self.bin.append(token)
                                self.bins.pop()
                                self.bin = self.bins[-1]
                                self.flag_adjacent_data = ""

                            else:

                                self.bin.append(token)
                                self.bins.pop()
                                a = literal()
                                self.bins[-1].append(a)
                                self.bin = a.val
                                self.bins.append(self.bin)
                                self.op_helper("clear", None)
                                self.olds.append(int(self.op_depth))
                            continue

                        case ":":

                            a = literal()
                            a.type = "dictionary value"
                            a.val = [token, []]
                            self.bin = a.val[-1]
                            self.bins.append(self.bin)
                            self.flag_adjacent_data = "keyvaldict"
                            continue

                        case "]":

                            self.bin.append(token)
                            self.bins.pop()
                            self.bins.pop()
                            self.bin = self.bins[-1]
                            self.flag_adjacent_data = "right after array"
                            self.perm2list.pop()
                            self.permanent_FAD2 = self.perm2list[-1] if len(self.perm2list) > 0 else ""
                            self.op_helper("clear", None)
                            self.op_helper("clear", None)
                            continue

                elif self.permanent_FAD2 == "in func params":

                    match token:

                        case ")":

                            self.bins.pop()
                            self.bin = self.bins[-1]
                            self.flag_adjacent_data = ""
                            self.perm2list.pop()
                            self.permanent_FAD2 = self.perm2list[-1] if len(self.perm2list) > 0 else ""
                            self.tokens.pop()
                            self.token = self.tokens[-1]
                            self.op_helper("clear", None)
                            self.op_helper("clear", None)
                            continue

                        case ",":
                            
                            self.bins.pop()
                            self.bin = self.bins[-1]
                            b = literal()
                            self.bin.append(b)
                            self.bin = b.val
                            self.bins.append(self.bin)
                            self.op_helper("clear", None)
                            self.olds.append(int(self.op_depth))
                            continue


                    match seperator:

                        case ",":

                            self.bin.append(token)
                            self.bins.pop()
                            self.bin = self.bins[-1]
                            b = literal()
                            self.bin.append(b)
                            self.bin = b.val
                            self.bins.append(self.bin)
                            self.op_helper("clear", None)
                            self.olds.append(int(self.op_depth))
                            continue

                        case ")":

                            self.bin.append(token)
                            self.bins.pop()
                            self.bin = self.bins[-1]
                            self.flag_adjacent_data = ""
                            self.perm2list.pop()
                            self.permanent_FAD2 = self.perm2list[-1] if len(self.perm2list) > 0 else ""
                            self.tokens.pop()
                            self.token = self.tokens[-1]
                            self.op_helper("clear", None)
                            self.op_helper("clear", None)
                            continue

                elif self.permanent_FAD2 == "TEMPLATE":

                    match token:

                        case ">":

                            self.bin.append(token)
                            self.bins.pop()
                            self.bins.pop()
                            self.bin = self.bins[-1]
                            self.perm2list.pop()
                            self.permanent_FAD2 = self.perm2list[-1] if len(self.perm2list) > 0 else ""
                            self.flags.pop()
                            self.op_helper("clear", None)
                            self.op_helper("clear", None)
                            continue

                        case ",":

                            self.bin.append(token)
                            self.bins.pop()
                            a = literal()
                            self.bin.append(a)
                            self.bin = a.val
                            self.bins.append(self.bin)
                            self.op_helper("clear", None)
                            self.olds.append(int(self.op_depth))
                            continue

                    match seperator:

                        case ">":

                            self.bin.append(token)
                            self.bins.pop()
                            self.bins.pop()
                            self.bin = self.bins[-1]
                            self.perm2list.pop()
                            self.permanent_FAD2 = self.perm2list[-1] if len(self.perm2list) > 0 else ""
                            self.flags.pop()
                            self.op_helper("clear", None)
                            self.op_helper("clear", None)
                            continue

                        case ",":

                            self.bin.append(token)
                            self.bins.pop()
                            a = literal()
                            self.bin.append(a)
                            self.bin = a.val
                            self.bins.append(self.bin)
                            self.op_helper("clear", None)
                            self.olds.append(int(self.op_depth))
                            continue

                match token:                    

                    case "," | "]" | "}":

                        if not self.permanent_FAD2 in ("in list", "in func params"):


                            if self.flag_adjacent_data == "after expr":
                                self.bins.pop()

                            self.bins.pop()
                            self.flags.pop()
                            stream.append(self.token)
                            self.token = None
                            a = KeywordToken()
                            a.name = seperator
                            a.line = i["LINE"]
                            a.word = i["COLUMN"]
                            stream.append(a)

                    case " ":  
                        pass

                    case "+":  self.op_helper(token, "ADD", to_end = False)
                    case "-":  self.op_helper(token, "SUB", to_end = False)
                    case "*":  self.op_helper(token, "MUL", to_end = False)
                    case "/":  self.op_helper(token, "DIV", to_end = False)
                    case "==": self.op_helper(token, "STE", to_end = False)
                    case "!=": self.op_helper(token, "SNE", to_end = False)
                    case ">=": self.op_helper(token, "SGE", to_end = False)
                    case "<=": self.op_helper(token, "SLE", to_end = False)
                    case ">~": self.op_helper(token, "WGE", to_end = False)
                    case "<~": self.op_helper(token, "WLE", to_end = False)
                    case "~":  self.op_helper(token, "WKE", to_end = False)
                    case "!~": self.op_helper(token, "WNE", to_end = False)
                    case ">":  self.op_helper(token, "LST", to_end = False)
                    case "<":  self.op_helper(token, "GRT", to_end = False)
                    case "??": self.op_helper(token, "EXO", to_end = False)
                    case "&":  self.op_helper(token, "BTA", to_end = False)
                    case "|":  self.op_helper(token, "BTO", to_end = False)
                    case "^":  self.op_helper(token, "BTX", to_end = False)
                    case "!":  self.op_helper(token, "BTN", to_end = False)
                    case "<<": self.op_helper(token, "BTL", to_end = False)
                    case ">>": self.op_helper(token, "BTR", to_end = False)

                match seperator:

                    case "(":

                        self.bin.append(token)
                        self.bin = token.params
                        self.bins.append(self.bin)
                        self.permanent_FAD2 = "in func params"
                        self.perm2list.append(self.permanent_FAD2)
                        b = literal()
                        self.bin.append(b)
                        self.bin = b.val
                        self.bins.append(self.bin)
                        self.token = token
                        self.tokens.append(token)
                        self.olds.append(int(self.op_depth))
                        self.op = "mega op"
                        self.ops.append(self.op)
                        self.op_depth += 1
                        self.olds.append(int(self.op_depth))

                    case "," | "]" | "}":

                        if not self.permanent_FAD2 in ("in list", "in func params"):

                            self.bin.append(token)

                            if self.flag_adjacent_data == "after expr":
                                self.bins.pop()

                            self.bins.pop()
                            self.flags.pop()
                            stream.append(self.token)
                            self.token = None
                            a = KeywordToken()
                            a.name = seperator
                            a.line = i["LINE"]
                            a.word = i["COLUMN"]
                            stream.append(a)

                    case " ":

                        match token:

                            case "and": self.op_helper(token, "LAN", token = self.memory.pop())
                            case "or":  self.op_helper(token, "LOR", token = self.memory.pop())
                            case "not": self.op_helper(token, "LNT", token = self.memory.pop())
                            case "in":  self.op_helper(token, "LIN", token = self.memory.pop())       
                            case _: self.memory.append(token)

                    case ".":  self.op_helper(seperator, "ACB", token)       
                    case "+":  self.op_helper(seperator, "ADD", token)
                    case "-":  self.op_helper(seperator, "SUB", token)
                    case "*":  self.op_helper(seperator, "MUL", token)
                    case "/":  self.op_helper(seperator, "DIV", token)
                    case "==": self.op_helper(seperator, "STE", token)
                    case "!=": self.op_helper(seperator, "SNE", token)
                    case ">=": self.op_helper(seperator, "SGE", token)
                    case "<=": self.op_helper(seperator, "SLE", token)
                    case ">~": self.op_helper(seperator, "WGE", token)
                    case "<~": self.op_helper(seperator, "WLE", token)
                    case "~":  self.op_helper(seperator, "WKE", token)
                    case "!~": self.op_helper(seperator, "WNE", token)
                    case ">":  self.op_helper(seperator, "LST", token)
                    case "<":  self.op_helper(seperator, "GRT", token)
                    case "??": self.op_helper(seperator, "EXO", token)
                    case "&":  self.op_helper(seperator, "BTA", token)
                    case "|":  self.op_helper(seperator, "BTO", token)
                    case "^":  self.op_helper(seperator, "BTX", token)
                    case "!":  self.op_helper(seperator, "BTN", token)
                    case "<<": self.op_helper(seperator, "BTL", token)
                    case ">>": self.op_helper(seperator, "BTR", token)

                    case "syntax assistant": 

                        continue

                    case _:

                        print(f"[ERROR]\n line: {i["LINE"]}; column: {i["COLUMN"]}; unnexpected operator: {seperator}")


        return stream

    def op_helper(self, op, opname, token = None, to_end = True, recursed = False):

        i = I

        if op == "clear":

            a = self.olds.pop()
            self.ops = self.ops[:a + 1]
            self.op_depth = a
            self.op = self.ops[-1]                    
            return
        
        presidence = self.ref_table[op]

        if self.ref_table[self.op] > presidence:

            l = literal()
            if to_end:
    
                self.bin.append(token)

            if op in ["?"]:

                if not self.bin:
                    
                    print(f"[ERROR]\n line: {i["LINE"]}; column: {i["COLUMN"]}; '{op}' is a unary postfix operator, operand not found")
                
                x = self.bin[-1]
                l.val.append(x)

            elif self.bin and not recursed:

                z = self.bin[-1]
                b = literal()
                b.val.append(z)
                self.bin[-1] = b

            elif not self.bin:

                if op == "-":
                    opname = "NVE"
                    op = "-ve"


                if not op in ["-ve", "not", "!"]:
                    
                    print(f"[ERROR]\n line: {i["LINE"]}; column: {i["COLUMN"]}; '{op}' is not a unary prefix operator")

            elif self.bin and recursed:

                z = list(self.bin)
                b = literal()
                b.val.append(z)
                self.bin.clear()
                self.bin.append(b)
                 
            self.bin.append({"OP": opname})
            if op in ["?"]:
                self.bin[-1] = l
                
            else:     
                a = literal()
                self.bin.append(a)
                self.bin = a.val
                self.bins.append(self.bin)

        elif self.ref_table[self.op] == presidence:

            if to_end:

                self.bin.append(token)


            if op in ["?"]:

                if not self.bin:
                    
                    print(f"[ERROR]\n line: {i["LINE"]}; column: {i["COLUMN"]}; '{op}' is a unary postfix operator, operand not found")
                
                x = self.bin[-1]
                l.val.append(x)


            elif not self.bin:

                if op == "-":
                    opname = "NVE"
                    op = "-ve"


                if not op in ["-ve", "not", "!"]:
                    
                    print(f"[ERROR]\n line: {i["LINE"]}; column: {i["COLUMN"]}; '{op}' is not a unary prefix operator")



            self.bins.pop()
            self.bin = self.bins[-1]

            self.bin.append({"OP": opname})
            if op in ["?"]:
                self.bin[-1] = l
                
            else:     
                a = literal()
                self.bin.append(a)
                self.bin = a.val
                self.bins.append(self.bin)
            return

        elif self.ref_table[self.op] < presidence:

            self.bins.pop()
          
            if to_end:

                self.bin.append(token)

            self.op_depth -= 1
            self.bin = self.bins[-1]
            self.ops.pop()
            self.op = "mega op" if len(self.ops) == 1 else self.ops[-1]
            self.op_helper(op, opname, token, to_end= False, recursed = True)
            return

        self.op = op 
        self.ops.append(op)
        self.op_depth += 1

class Lexer:
    def __init__(self):
        # states explain which part of the lexer is active right now:
        # - norm: normal scanning mode
        # - instring: inside a quoted string
        # - in multiline comment: inside a (# ... #) block comment
        # - in single line comment: after # until newline
        # - in function params: reading the parameter list after a function name
        self.states = [
            "norm",
            "in string",
            "in multiline comment",
            "in single line comment",
            "in string formatting"
        ]
        self.bucket = []
        self.state = self.states[0]
        self.current_bucket = ""
        self.lines = 1
        self.letters = 0
        self.index = 0
        self.current_state = self.state
        self.state_queue = [self.states[0]]

    def lex_code(self, source_text):

        code = source_text
        quotes = ["'", '"']
        separators = "[]{ },.()+-/*=:<>!?^&|"
        self.state = self.states[0]
        self.current_bucket = ""
        self.lines = 1
        self.letters = 0
        self.index = 0
        current_quote = ""
        currentqtlist = [""]

        while self.index < len(code):
            char = code[self.index]

            if char == "\n":
                # newline marks the end of the current source line.
                self.lines += 1
                self.letters = 0
                self.index += 1

                if self.state == self.states[3]:

                    self.change_state2("closing", 0)

                continue

            if (self.index + 1 < len(code)) and ((char == "(" and code[self.index + 1] == "#")or (char == "#" and code[self.index + 1] == ")")):
                # comment markers: (# ... #) style comment blocks.
                if self.state == self.states[1]:
                    self.current_bucket += char
                    self.advance_position()
                    continue

                if (
                    char == "(" and code[self.index + 1] == "#"
                ) and (self.state != self.states[2]):
                    self.change_state2("opening", 2)
                    self.letters += 2
                    self.index += 2
                    continue

                if (
                    char == "#" and code[self.index + 1] == ")"
                ) and (self.state == self.states[2]):
                    self.change_state2("closing", 0)
                    self.index += 2
                    self.letters += 2
                    continue

            if char == "/" and code[self.index + 1] == "/" and self.state == self.states[0]:
                # Single-line comment: ignore everything until the next newline.
                # This lets the lexer skip comment text without creating tokens.
                self.change_state2("opening", 3)
                self.advance_position()
                continue

            if char in separators and self.state == self.states[0]:

                if char == " ":

                    if (self.current_bucket in KEYWORDS) or (code[self.index:].startswith(tuple([word + " " for word in KEYWORDS]))):

                        self.add_token_to_bucket(
                            self.current_bucket.strip(),
                            self.lines,                        
                            self.letters,
                            char,
                        )

                    self.advance_position()
                    continue

                if (char + code[self.index+1]) in ["<<", ">>", "!=", ">=", "<=", "=="]:

                    self.add_token_to_bucket(
                        self.current_bucket.strip(),
                        self.lines,                        
                        self.letters,
                        char+ code[self.index + 1]
                    )

                    self.current_bucket = ""
                    
                    self.index += 2
                    self.letters += 2
                    continue
                    
                if not self.current_bucket:

                    self.add_token_to_bucket(
                        char,
                        self.lines,
                        self.letters,
                        "syntax assistant",
                        )
                    self.advance_position()
                    continue

                self.add_token_to_bucket(
                    self.current_bucket.strip(),
                    self.lines,                        
                    self.letters,
                    char,
                )

                self.advance_position()
                continue

            if self.state != self.states[0]:

                if self.state == self.states[1] and char != current_quote:
                    # Regular characters inside a string get appended to the
                    # active buffer and do not affect structural parsing.
                    if char == "\\":
                        self.current_bucket += char
                        self.current_bucket += code[self.index+1]
                        self.index += 2
                        self.letters += 2
                        continue

                    self.current_bucket += char
                    self.advance_position()
                    continue

                if self.state == self.states[2] and ((self.index + 1 < len(code)) and not ((char == "(" and code[self.index + 1] == "#") or (char == "#" and code[self.index + 1] == ")"))) and char != "\n":
                    self.advance_position()
                    continue

                if self.state == self.states[3] and char != "\n":
                    self.advance_position()
                    continue

            if char in quotes:
                # string boundaries: start or end a quoted string segment.

                if self.state == self.states[1] and char == current_quote:

                    self.change_state2("closing", 0)
                    self.current_bucket += char
                    self.advance_position()
                    currentqtlist.pop()
                    current_quote = currentqtlist[-1]
                    continue

                if self.state in (self.states[0], self.states[4]):
                    self.change_state2("opening", 1)
                    self.current_bucket += char
                    current_quote = char
                    currentqtlist.append(char)
                    self.advance_position()
                    continue

                self.current_bucket += char
                self.advance_position()
                continue

            self.advance_position()
            self.current_bucket += char
            continue
            

        return self.bucket

    def add_token_to_bucket(self, token_name, line_number, word_position, token_data):
        # Create a token object and store it in the current lexing bucket.
        token = {
            "NAME":token_name,
            "LINE": line_number,
            "COLUMN": word_position,
            "SEPERATOR": token_data
        }
        self.bucket.append(token)
        self.current_bucket = ""

    def advance_position(self):
        # move the scanner forward by one character.
        self.letters += 1
        self.index += 1

    def change_state2(self, p, state_index):

        if not self.state_queue:
            self.state_queue = [self.states[0]]

        if self.state == self.states[state_index]:
            if not self.state_queue:
                self.state_queue = [self.states[0]]
            return

        if state_index == 0 and p != "closing":
            self.state_queue.clear()
            self.state = self.states[0]
            if not self.state_queue:
                self.state_queue = ["norm"]
            return

        if p == "closing":
            if self.state_queue:
                self.state = self.state_queue.pop()
            else:
                self.state_queue = [self.states[0]]
                self.state = self.states[0]
            return

        else :
            self.state_queue.append(self.state)
            self.state = self.states[state_index]
            if not self.state_queue:
                self.state_queue = [self.states[0]]
            return

class Ast_builder:
    def __init__(self):
        # Root node of the syntax tree.
        self.code_root = KeywordToken()
        self.code_root.name = "root"
        self.main_stack = []
        self.bracket_stack = []
        self.curly_brace_stack = []
        self.pending_child_stack = []
        self.prop_stack = []
        self.root_queue = [self.code_root]
        self.current_scope_root = self.code_root
        self.are_attributes_active = False

    def build(self, stream):

        for token in stream:

            self.add(token)

        return self.code_root

    def add(self, token):
        # Keep track of the scope we were inside before this token is processed.
        original_node = self.current_scope_root
        if token.name == "[":
            self.bracket_stack.append(token)
            if original_node:
                self.attach_pending_children(original_node)

        elif token.name == "]":
            self.close_list_scope()

        elif token.name == "{":
            self.curly_brace_stack.append({token.name: self.current_scope_root})
            if original_node:
                self.begin_attribute_section(original_node)

        elif token.name == "}":
            self.finish_attribute_section(self.curly_brace_stack[-1]["{"] if self.curly_brace_stack else None)
            self.curly_brace_stack.pop(-1)

        elif token.name:

            if token.name == "," and not self.are_attributes_active:
                if self.root_queue:
                    self.root_queue.pop()
                if self.root_queue:
                    self.current_scope_root = self.root_queue[-1]
                else:
                    self.current_scope_root = self.code_root
                return

            elif self.are_attributes_active:
                if token.name == ",":
                    return
                self.prop_stack.append(token)

            else:
                previous_scope = self.current_scope_root
                previous_scope.body.append(token)
                self.root_queue.append(token)
                token.parent = previous_scope
                self.current_scope_root = token

        self.main_stack.append(token)

    def attach_pending_children(self, node):

        if len(self.root_queue) > 1 and node is not self.root_queue[-1]:
            self.current_scope_root = node
            self.root_queue.append(node)

    def close_list_scope(self):
        # Leave the current nested list scope and restore the parent scope.
        if self.bracket_stack:
            self.bracket_stack.pop(-1)

        if self.root_queue:
            self.root_queue.pop(-1)

        if self.root_queue:
            self.current_scope_root = self.root_queue[-1]
        else:
            self.root_queue = [self.code_root]

    def begin_attribute_section(self, node):
        if not isinstance(self.current_scope_root, KeywordToken):
            return
        self.are_attributes_active = True

    def finish_attribute_section(self, node):
        self.current_scope_root.props = list(self.prop_stack)
        self.prop_stack.clear()

class Rune_compiler:

    def __init__(self):
        
        self.vars = {}

    def print1(self, ast):
        """Convert the parsed token tree into a JSON-friendly structure."""
        if ast is None:
            return None

        if isinstance(ast, (str, int, float, bool)):
            return ast

        if isinstance(ast, (list, tuple, set)):
            return [self.print1(item) for item in ast]

        if isinstance(ast, dict):
            return {str(key): self.print1(value) for key, value in ast.items()}

        if isinstance(ast, KeywordToken):
            return {
                "node_type": "keywordToken",
                "name": getattr(ast, "name", None),
                "line": getattr(ast, "line", None),
                "word": getattr(ast, "word", None),
                "attributes": [self.print1(prop) for prop in getattr(ast, "props", [])],
                "children": [self.print1(child) for child in getattr(ast, "body", [])],
                "data": self.print1(getattr(ast, "data", None)),
            }

        if isinstance(ast, PropertyToken):
            return {
                "node_type": "propertyToken",
                "name": getattr(ast, "name", None),
                "line": getattr(ast, "line", None),
                "word": getattr(ast, "word", None),
                "type": getattr(ast, "type", None),
                "value": self.print1(getattr(ast, "val", None)),
                "full_name": getattr(ast, "fullname", None),
                "ref": getattr(ast, "ref", None),
                "html_bool_attribute": getattr(ast, "is_html_bool_attribute", False),
                "html_key_val_attribute": getattr(ast, "is_html_key_val_attribute", False),
                "js_attribute": getattr(ast, "is_js_attribute", False),
            }

        if isinstance(ast, VariableToken):
            return {
                "node_type": "variableToken",
                "name": getattr(ast, "name", None),
                "line": getattr(ast, "line", None),
                "word": getattr(ast, "word", None),
                "type": getattr(ast, "type", None),
                "value": self.print1(getattr(ast, "value", None)),
                "mod": getattr(ast, "mod", None),
                "is_modification": getattr(ast, "is_modification", False),
                "data": self.print1(getattr(ast, "data", None)),
            }

        if isinstance(ast, FunctionToken):
            return {
                "node_type": "function",
                "name": getattr(ast, "name", None),
                "parameters": getattr(ast, "params", None),
                "return_value": getattr(ast, "returnVal", None),
                "return_type": getattr(ast, "returnType", None),
                "type": getattr(ast, "metatype", None),
                "line": getattr(ast, "line", None),
                "word": getattr(ast, "word", None),
                "decorators": getattr(ast, "decorators", None),
                "body": [self.print1(node) for node in getattr(ast, "body", [])],
            }

        if isinstance(ast, class_):
            return {
                "node_type": "class",
                "name": getattr(ast, "name", None),
                "line": getattr(ast, "line", None),
                "word": getattr(ast, "word", None),
                "decorators": getattr(ast, "decorators", None),
                "export": getattr(ast, "export", False),
                "dataclass": getattr(ast, "dataclass", False),
                "children": [
                    self.print1(child) for child in getattr(ast, "body", [])
                ],
            }

        if isinstance(ast, Statement):
            return {
                "node_type": "statement",
                "name": getattr(ast, "name", None),
                "line": getattr(ast, "line", None),
                "word": getattr(ast, "word", None),
                "data": self.print1(getattr(ast, "data", None)),
                "condition": self.print1(getattr(ast, "condition", None)),
                "body": [self.print1(node) for node in getattr(ast, "body", [])],
            }

        if isinstance(ast, Block):
            return {
                "node_type": "block",
                "name": getattr(ast, "name", None),
                "line": getattr(ast, "line", None),
                "word": getattr(ast, "word", None),
                "body": [self.print1(node) for node in getattr(ast, "body", [])],
            }

        if hasattr(ast, "__dict__"):
            safe_fields = {}
            for key, value in vars(ast).items():
                if key == "parent":
                    continue
                safe_fields[key] = self.print1(value)
            return {"node_type": type(ast).__name__, **safe_fields}

        return {"node_type": type(ast).__name__, "value": str(ast)}

    def compile(self, src, l = ""):
            

        print("source code  \n \n " , src , "\n \n parsed AST : \n \n")

        ast_builder = Ast_builder()
        parser = Parser()
        lexer = Lexer()

        b = ""

        a = lexer.lex_code(src)
        a = parser.parse(a)
        a = ast_builder.build(a)                      
        b = json.dumps(self.print1(a), indent=3)
        print(b)
        

compiler = Rune_compiler()
           
compiler.compile(INPUT_TEXT)
