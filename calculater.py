#第一阶段（现在）

#👉 Python 做解释器

#目标：

#Token → AST → 计算结果
#成功,已经可以正确计算出四则运算的代数表达式的结果

class Token:
    def __init__(self, type, value):
        self.type = type
        self.value = value
    def __repr__(self):
        return f"Token({self.type}, {self.value})"

class NumberNode:
    def __init__(self, value):
        self.value = value
    def __repr__(self):
        return f"NumberNode({self.value})"

class BinOpNode:
    def __init__(self,left,op,right):
        self.left = left
        self.right = right
        self.op = op
    def __repr__(self):
        return f"BinOpNode({self.left}, {self.op}, {self.right})"
#字符结点
class VarNode:

    def __init__(self,name):
        self.name = name

    def __repr__(self):
        return f"VarNode({self.name})"
#赋值结点
class AssignNode:
    def __init__(self,name,rightAST):
        self.name = name
        self.rightAST = rightAST

    def __repr__(self):
        return f"AssignNode({self.name},{self.rightAST})"

class ProgrameNode:
    def __init__(self,statements):
        self.statements = statements
    def __repr__(self):
        return f"ProgrameNode({self.statements})"


def evaluate(node,env):
    if isinstance(node,NumberNode):
        return node.value
    elif isinstance(node,BinOpNode) :
        left = evaluate(node.left,env)
        right = evaluate(node.right,env)
        op = node.op    
        if op in "+":
            sum = left + right
        if op in "-":
            sum = left - right
        if op in "*":
            sum = left * right
        if op in "/":
            sum = left / right
        return sum
    elif isinstance(node,VarNode):
        if node.name in env:
            return env[node.name]
        else:
            raise Exception(f"未定义变量: {node.name}")
            
    elif isinstance(node,AssignNode):
        value = evaluate(node.rightAST,env)
        env[node.name] = value
        return value
    elif isinstance(node,ProgrameNode):
        result = None
        for statement in node.statements:
            result = evaluate(statement,env)
        return result


def tokenize(text):
    num  = ""
    words = ""
    for i,ch in enumerate(text):
        
        if ch.isdigit():
            
            num+=ch
            
        elif ch in "/-+*":
            if num:
                yield Token("NUMBER", int(num))
                num = ""
            if words:
                yield Token("IDENT",words)
                words = ""
            yield Token("OPERATOR", ch)
        elif ch in "()":
            if num:
                yield Token("NUMBER", int(num))
                num = ""
            if words:
                yield Token("IDENT",words)
                words = ""
            if ch == "(":
                yield Token("LPAREN", ch)
            elif ch == ")":
                yield Token("RPAREN", ch)
        elif ch.isspace():
            if num:
                yield Token("NUMBER", int(num))
                num = ""
            if words:
                yield Token("IDENT",words)
                words = ""
            continue
        elif ch in "=":
            if num:
                yield Token("NUMBER", int(num))
                num = ""
            if words:
                yield Token("IDENT",words)
                words = ""
            yield Token("ASSIGN","=")
        elif ch.isalpha() :

            if num:
                yield Token("NUMBER", int(num))
                num = ""
            
            words += ch
            #第一层,如果下一个字符没有到边界
            if i+1 < len(text):
                next_word = text[i+1]
                #第一种可能,下一个词是字符,说明需要继续吃
                if next_word.isalpha():
                    continue
            #下一个词不是字符了,或者到边界了,说明断了,要yield TOKEN并且复位
            else:
                yield Token("IDENT",words) 
                words = ""
    
    if num:
        yield Token("NUMBER", int(num))
#expr的定义:  expr = term (+ term | - term)*

#Parser类用于接收完整的表达式
class Parser:
    def __init__(self,tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[self.pos]

    def eat(self):
        self.pos+=1
        if self.pos<len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else :
            self.current_token = None
        #parse用来进行寻找下一整个表达式,同时如果找到赋值语句也会处理
    def parse(self):
        if (
            self.current_token
            
            and self.current_token.type =="IDENT"

            and self.pos + 1 <= len(self.tokens)-1

            and self.tokens[self.pos+1].type == "ASSIGN"

        ):
            name = self.current_token.value
            self.eat()
            self.eat()
            rightAST = self.expr()
            return AssignNode(name,rightAST)

        else:  
            node = self.expr()
            if self.current_token is not None:
                raise Exception(f"语法错误：多余的 token: {self.current_token}")
            return node
    
    def expr(self):
        left = self.term()
        while self.current_token and self.current_token.type == "OPERATOR" and self.current_token.value in "+-":
            op = self.current_token.value
            self.eat()
            right = self.term()
            left = BinOpNode(left, op, right)
        return left



    def term(self):
        left = self.factor()
        while self.current_token and self.current_token.type == "OPERATOR" and self.current_token.value in "*/":
            op = self.current_token.value
            self.eat()
            right = self.factor()
            left = BinOpNode(left, op, right)
        return left



    def factor(self):
        if self.current_token:
            token = self.current_token

            if token.type == "NUMBER":
                self.eat()
                return NumberNode(token.value)
            
            elif token.type == "LPAREN":
                self.eat()
                node = self.expr()
                self.eat()
                return node

            elif token.type =="IDENT":
                name = token.value
                self.eat()
                return VarNode(name)
        else:
            raise Exception("语法错误：缺少表达式")


            
                
def parse_program(text):
    statements = []

    lines = text.splitlines()

    for line in lines:
        if line.strip() == "":
            continue
        try:
            tokens = list(tokenize(line))
            parser = Parser(tokens)
            ast = parser.parse()
            statements.append(ast)
        except Exception as e:
            print("错误:", e)
            print("-" * 30)
            return

    return ProgrameNode(statements)                

            
            


env = {}      


def  run(text):
    try:
        tokens = list(tokenize(text))
        parser = Parser(tokens)
        ast = parser.parse()
        result = evaluate(ast, env)
    except Exception as e:
        print("错误:", e)
        print("-" * 30)
        return

    print("输入:", text)
    print("AST:", ast)
    print("结果:", result)
    print("环境:", env)
    print("-" * 30)
    

# def run_splitlines(text_lines):
#     lines = text_lines.splitlines()
#     for i in lines:
#         run(i)


# run("ab = 10")
# run("ab + 1 + 2")

# run("x + 1")
# run("1 +")
# run("(1 + 2")
# run("1 2")
# run("a =")
# run("")
# run("10 / 0")


# test = "ab+1+2"
# tokens = list(tokenize(test))

# print(tokens)
# parser = Parser(tokens)
# ast = parser.parse()

# print(ast)
# print(evaluate(ast,env))

#成功实现字符串分行
texts = """
a = 10
a + 1
"""
node = parse_program(texts)

# print(node)
print(evaluate(node,env))

#parse_program函数的目的是:分割多行字符串 
# ,对于每一行,仿照之前的操作,先切分成t oken,
# 然后把tokens丢进Parser类初始化类,
# 然后用Parser类里的parse函数来创造抽象语法树,
# 把每一句的抽象语法树加入statements列表中,
# 最后把这个列表传给ProgramNode类并返回这个类,
# 这个类定义就是接受statements.