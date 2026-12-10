import sys, re
from pathlib import Path

KEYWORDS = set('class constructor function method field static var int char boolean void true false null this let do if else while return'.split())
SYMBOLS = set('{}()[].,;+*/-&|<>=~')

class JackError(Exception): pass

class Tokenizer:
    def __init__(self, source):
        source = re.sub(r'/\*.*?\*/', ' ', source, flags=re.S)
        source = re.sub(r'//[^\n]*', ' ', source)
        self.tokens = re.findall(r'"[^"\n]*"|[A-Za-z_][A-Za-z_0-9]*|\d+|[{}()\[\].,;+*/&|<>=~-]', source)
        self.i = 0
    def has(self): return self.i < len(self.tokens)
    def peek(self): return self.tokens[self.i] if self.has() else ''
    def pop(self):
        if not self.has(): raise JackError('Unexpected end of input')
        t=self.tokens[self.i]; self.i+=1; return t
    def eat(self, expected=None):
        t=self.pop()
        if expected is not None and t != expected: raise JackError(f'Expected {expected!r}, got {t!r}')
        return t

class SymbolTable:
    def __init__(self): self.class_scope={}; self.sub_scope={}; self.counts={'static':0,'field':0,'argument':0,'var':0}
    def start_subroutine(self): self.sub_scope={}; self.counts['argument']=0; self.counts['var']=0
    def define(self,name,typ,kind):
        idx=self.counts[kind]; self.counts[kind]+=1
        (self.class_scope if kind in ('static','field') else self.sub_scope)[name]=(typ,kind,idx)
    def find(self,name): return self.sub_scope.get(name,self.class_scope.get(name))
    def count(self,kind): return self.counts[kind]
    def segment(self,kind): return {'static':'static','field':'this','argument':'argument','var':'local'}[kind]

class VMWriter:
    def __init__(self): self.lines=[]
    def write(self,*parts): self.lines.append(' '.join(map(str,parts)))
    def push(self,seg,i): self.write('push',seg,i)
    def pop(self,seg,i): self.write('pop',seg,i)
    def output(self): return '\n'.join(self.lines)+'\n'

class CompilationEngine:
    OPS={'+':'add','-':'sub','&':'and','|':'or','<':'lt','>':'gt','=':'eq'}
    def __init__(self,source):
        self.t=Tokenizer(source); self.sym=SymbolTable(); self.vm=VMWriter(); self.cls=''; self.sub=''; self.label_id=0; self.subkind=''
    def peek(self): return self.t.peek()
    def eat(self,x=None): return self.t.eat(x)
    def ident(self):
        x=self.eat()
        if not re.match(r'^[A-Za-z_][A-Za-z_0-9]*$',x) or x in KEYWORDS: raise JackError(f'Expected identifier, got {x!r}')
        return x
    def newlabel(self,p): self.label_id+=1; return f'{p}{self.label_id}'
    def pushvar(self,n):
        x=self.sym.find(n)
        if not x: raise JackError(f'Undefined identifier: {n}')
        typ,kind,idx=x; self.vm.push(self.sym.segment(kind),idx); return typ
    def popvar(self,n):
        x=self.sym.find(n)
        if not x: raise JackError(f'Undefined identifier: {n}')
        typ,kind,idx=x; self.vm.pop(self.sym.segment(kind),idx)
    def compile(self):
        self.eat('class'); self.cls=self.ident(); self.eat('{')
        while self.peek() in ('static','field'): self.class_var()
        while self.peek() in ('constructor','function','method'): self.subroutine()
        self.eat('}')
        if self.t.has(): raise JackError(f'Unexpected token {self.peek()}')
        return self.vm.output()
    def class_var(self):
        kind=self.eat(); typ=self.eat();
        while True:
            self.sym.define(self.ident(),typ,kind)
            if self.peek()!=',': break
            self.eat(',')
        self.eat(';')
    def subroutine(self):
        self.subkind=self.eat(); self.eat(); self.sub=self.ident(); self.sym.start_subroutine()
        if self.subkind=='method': self.sym.define('this',self.cls,'argument')
        self.eat('('); self.parameter_list(); self.eat(')'); self.eat('{')
        while self.peek()=='var': self.var_dec()
        nlocals=self.sym.count('var')
        self.vm.write('function',f'{self.cls}.{self.sub}',nlocals)
        if self.subkind=='constructor':
            self.vm.push('constant',self.sym.count('field')); self.vm.write('call','Memory.alloc',1); self.vm.pop('pointer',0)
        elif self.subkind=='method': self.vm.push('argument',0); self.vm.pop('pointer',0)
        while self.peek() in ('let','if','while','do','return'): self.statement()
        self.eat('}')
    def parameter_list(self):
        if self.peek()==')': return
        while True:
            typ=self.eat(); name=self.ident(); self.sym.define(name,typ,'argument')
            if self.peek()!=',': break
            self.eat(',')
    def var_dec(self):
        self.eat('var'); typ=self.eat()
        while True:
            self.sym.define(self.ident(),typ,'var')
            if self.peek()!=',': break
            self.eat(',')
        self.eat(';')
    def statement(self):
        k=self.peek()
        if k=='let': self.let_statement()
        elif k=='if': self.if_statement()
        elif k=='while': self.while_statement()
        elif k=='do': self.do_statement()
        elif k=='return': self.return_statement()
        else: raise JackError(f'Unexpected statement {k!r}')
    def let_statement(self):
        self.eat('let'); name=self.ident(); isarr=self.peek()=='['
        if isarr:
            self.eat('['); self.pushvar(name); self.expression(); self.eat(']'); self.vm.write('add')
        self.eat('='); self.expression(); self.eat(';')
        if isarr: self.vm.pop('temp',0); self.vm.pop('pointer',1); self.vm.push('temp',0); self.vm.pop('that',0)
        else: self.popvar(name)
    def if_statement(self):
        self.eat('if'); self.eat('('); self.expression(); self.eat(')')
        yes=self.newlabel('IF_TRUE'); no=self.newlabel('IF_FALSE'); end=self.newlabel('IF_END')
        self.vm.write('if-goto',yes); self.vm.write('goto',no); self.vm.write('label',yes)
        self.eat('{'); self.statements_until('}'); self.eat('}')
        if self.peek()=='else':
            self.vm.write('goto',end); self.vm.write('label',no); self.eat('else'); self.eat('{'); self.statements_until('}'); self.eat('}'); self.vm.write('label',end)
        else: self.vm.write('label',no)
    def while_statement(self):
        self.eat('while'); exp=self.newlabel('WHILE_EXP'); end=self.newlabel('WHILE_END')
        self.vm.write('label',exp); self.eat('('); self.expression(); self.eat(')'); self.vm.write('not'); self.vm.write('if-goto',end)
        self.eat('{'); self.statements_until('}'); self.eat('}'); self.vm.write('goto',exp); self.vm.write('label',end)
    def do_statement(self):
        self.eat('do'); self.call_subroutine(); self.eat(';'); self.vm.pop('temp',0)
    def return_statement(self):
        self.eat('return')
        if self.peek()!=';': self.expression()
        else: self.vm.push('constant',0)
        self.eat(';'); self.vm.write('return')
    def statements_until(self,end):
        while self.peek() and self.peek()!=end: self.statement()
    def expression(self):
        self.term()
        while self.peek() in ('+','-','*','/','&','|','<','>','='):
            op=self.eat(); self.term()
            if op=='*': self.vm.write('call','Math.multiply',2)
            elif op=='/': self.vm.write('call','Math.divide',2)
            else: self.vm.write(self.OPS[op])
    def term(self):
        x=self.peek()
        if x=='(':
            self.eat('('); self.expression(); self.eat(')')
        elif x in ('-','~'):
            op=self.eat(); self.term(); self.vm.write('neg' if op=='-' else 'not')
        elif x.startswith('"'):
            s=self.eat()[1:-1]; self.vm.push('constant',len(s)); self.vm.write('call','String.new',1)
            for c in s: self.vm.push('constant',ord(c)); self.vm.write('call','String.appendChar',2)
        elif x.isdigit(): self.vm.push('constant',self.eat())
        elif x in ('true','false','null','this'):
            v=self.eat()
            if v=='true': self.vm.push('constant',0); self.vm.write('not')
            elif v in ('false','null'): self.vm.push('constant',0)
            else: self.vm.push('pointer',0)
        else:
            name=self.ident()
            if self.peek()=='[':
                self.eat('['); self.pushvar(name); self.expression(); self.eat(']'); self.vm.write('add'); self.vm.pop('pointer',1); self.vm.push('that',0)
            elif self.peek() in ('.','('): self.call_subroutine(name)
            else: self.pushvar(name)
    def call_subroutine(self,first=None):
        n=0
        if first is None: first=self.ident()
        if self.peek()=='.':
            self.eat('.'); second=self.ident(); obj=self.sym.find(first)
            if obj:
                self.pushvar(first); n=1; target=f'{obj[0]}.{second}'
            else: target=f'{first}.{second}'
        else:
            self.vm.push('pointer',0); n=1; target=f'{self.cls}.{first}'
        self.eat('('); n+=self.expression_list(); self.eat(')'); self.vm.write('call',target,n)
    def expression_list(self):
        n=0
        if self.peek()==')': return 0
        while True:
            self.expression(); n+=1
            if self.peek()!=',': break
            self.eat(',')
        return n

def compile_file(path):
    src=path.read_text(encoding='utf-8-sig')
    out=CompilationEngine(src).compile()
    target=path.with_suffix('.vm'); target.write_text(out,encoding='utf-8')
    print(f'Compiled: {path} -> {target}')

def main():
    if len(sys.argv)!=2:
        print('Usage: python JackCompiler.py <file.jack | directory>'); return 2
    p=Path(sys.argv[1])
    if not p.exists(): print(f'Path not found: {p}'); return 2
    files=[p] if p.is_file() and p.suffix.lower()=='.jack' else sorted(p.glob('*.jack')) if p.is_dir() else []
    if not files: print('No .jack files found.'); return 1
    failed=False
    for f in files:
        try: compile_file(f)
        except Exception as e: failed=True; print(f'ERROR in {f}: {e}')
    return 1 if failed else 0

if __name__=='__main__': raise SystemExit(main())
