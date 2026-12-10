"""Limited offline DOM helpers; no scraper import, network, or third-party packages."""
import ast
from html.parser import HTMLParser

class TreeParser(HTMLParser):
    # A fragment parser sufficient for balanced synthetic card markup, not HTML5 browser repair.
    VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root={'tag':'document','attrs':{},'children':[]};self.stack=[self.root]
    def handle_starttag(self,tag,attrs):
        node={'tag':tag,'attrs':dict((k,v if v is not None else '') for k,v in attrs),'children':[]}
        self.stack[-1]['children'].append(node)
        if tag not in self.VOID:self.stack.append(node)
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in self.VOID:self.handle_endtag(tag)
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i]['tag']==tag:
                del self.stack[i:];break
    def handle_data(self,data):self.stack[-1]['children'].append(data)

def tree(html):
    p=TreeParser();p.feed(html);p.close();return p.root

def constants(source):
    out={}
    for node in ast.parse(source).body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
            try:out[node.targets[0].id]=ast.literal_eval(node.value)
            except (ValueError,TypeError):pass
    return out
