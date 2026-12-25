"""Opt-in MiniLang case study: render source-backed diagrams and recorded compiler artifacts."""
import json, re

def case_study(item, root, markdown, inline, e, asset):
    data_path = root/"assets"/"compiler-examples.json"
    if not data_path.is_file(): data_path = root/"compiler-examples.json"
    data=json.loads(data_path.read_text(encoding="utf-8"))
    examples={x["id"]:x for x in data["examples"]}
    def code(text,lang=""):
        # Token highlighting only for ordinary source words, numeric literals and comments.
        pattern = r'(?P<comment>//[^\n]*|#[^\n]*)|(?P<keyword>\b(?:let|while|if|else|print|return|std|string|int|void|bool|for|new|throw|true|false|goto|ifFalse)\b)|(?P<number>\b\d+\b)'
        if not lang: return '<pre><code>'+e(text.rstrip())+'</code></pre>'
        pos=0; parts=[]
        for m in re.finditer(pattern,text):
            parts.append(e(text[pos:m.start()]))
            parts.append(f'<span class="syntax-{m.lastgroup}">{e(m.group())}</span>'); pos=m.end()
        parts.append(e(text[pos:]))
        return '<pre><code>'+''.join(parts)+'</code></pre>'
    def table(rows):
        header,*body=rows
        return '<div class="case-table-wrap"><table class="case-table"><thead><tr>'+''.join('<th scope="col">'+inline(x,"../")+'</th>' for x in header)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+inline(x,"../")+'</td>' for x in r)+'</tr>' for r in body)+'</tbody></table></div>'
    def architecture():
        stages=[("MiniLang source","Integer-based language"),("Parser + Lexer","On-demand tokenization → AST"),("Semantic analysis","Symbol-table checks"),("Optimizer","In-place AST transformations"),("IR generator","Three-address instructions"),("Structured IR builder","IRInstruction vector"),("Assembly generator","Stack map → GNU AT&T x86-64"),("test.s","Assembly output")]
        return '<figure class="case-figure"><ol class="pipeline">'+''.join(f'<li><strong>{e(a)}</strong><small>{e(b)}</small></li>' for a,b in stages)+'</ol></figure>'
    def ast():
        return '<figure class="case-figure"><div class="ast-pair"><div class="ast-pane"><strong>Before</strong><div class="ast-node">LetStatement · limit</div><div class="ast-edge"></div><div class="ast-node">BinaryExpression · +</div><div class="ast-children"><div class="ast-node">Number · 1</div><div class="ast-node">Number · 2</div></div></div><div class="ast-pane"><strong>After constant folding</strong><div class="ast-node">LetStatement · limit</div><div class="ast-edge"></div><div class="ast-node">Number · 3</div></div></div><figcaption>The <code>let</code> statement remains, but its two operands and operation become one number node, simplifying the tree.</figcaption></figure>'
    def language_spec():
        spec=[("Values","Signed 64-bit integers; decimal literals; zero is false, nonzero is true."),
              ("Declarations","Top-level let declarations with mandatory initialization; assignment to existing variables."),
              ("Expressions","Arithmetic +, -, *, /, %; signed comparisons ==, !=, <, <=, >, >=; parentheses."),
              ("Statements","let, reassignment, print, if/else, while; braces delimit branch and loop bodies."),
              ("Arithmetic behavior","Addition, subtraction and multiplication wrap modulo 2^64. Invalid constant division or remainder is diagnosed; invalid runtime division traps.")]
        grammar="""program     = { statement } ;
statement   = "let" identifier "=" expression ";"
            | identifier "=" expression ";"
            | "print" "(" expression ")" ";"
            | "if" "(" expression ")" block [ "else" block ]
            | "while" "(" expression ")" block ;
block       = "{" { statement } "}" ;
expression  = sum [ comparison sum ] ;
comparison  = "==" | "!=" | "<" | "<=" | ">" | ">=" ;
sum         = product { ("+" | "-") product } ;
product     = primary { ("*" | "/" | "%") primary } ;
primary     = number | identifier | "(" expression ")" ;
number      = digit { digit } ;
identifier  = (letter | "_") { letter | digit | "_" } ;"""
        return '<details class="language-spec"><summary>MiniLang language specification and grammar</summary>'+table([["Feature","Supported behavior"]]+[list(x) for x in spec])+code(grammar,"text")+'<p class="demo-note">Grammar describes the parser; semantic analysis additionally rejects declarations inside blocks, duplicate declarations and undeclared variables. Unary minus and chained unparenthesized comparisons are not supported.</p></details>'
    def precedence():
        def tree(left=False):
            if left:
                return '<div class="tree"><div class="tree-node">+</div><div class="tree-branches"><div><div class="tree-node">−</div><div class="tree-branches"><div><div class="tree-node">10</div></div><div><div class="tree-node">3</div></div></div></div><div><div class="tree-node">2</div></div></div></div>'
            return '<div class="tree"><div class="tree-node">+</div><div class="tree-branches"><div><div class="tree-node">2</div></div><div><div class="tree-node">×</div><div class="tree-branches"><div><div class="tree-node">3</div></div><div><div class="tree-node">4</div></div></div></div></div></div>'
        order=["parseComparison()","parseAddSub()","parseMulDiv()","parsePrimary()"]
        return '<figure class="case-figure engineering-figure"><div class="figure-title">Expression parsing</div><div class="diagram-grid"><div class="diagram-pane"><h4>Function calling order</h4><ol class="call-chain">'+''.join(f'<li><code>{e(x)}</code></li>' for x in order)+'</ol><p class="diagram-caption">Lower precedence → higher precedence</p></div><div class="diagram-pane"><h4>Precedence: 2 + 3 * 4</h4>'+tree()+'<p class="diagram-caption">Multiplication forms the right subtree of addition.</p></div><div class="diagram-pane"><h4>Left associativity: 10 - 3 + 2</h4>'+tree(True)+'<p class="diagram-caption">The first subtraction becomes the left subtree of addition.</p></div></div><figcaption>The parser constructs the tree without evaluating expressions. Parentheses can override the default order.</figcaption></figure>'
    def control_flow():
        return """<figure class="case-figure engineering-figure"><div class="figure-title">While-loop lowering</div><div class="diagram-grid two"><div class="diagram-pane">
<svg viewBox="0 0 320 292" role="img" aria-label="Loop flow: L0 reevaluates the condition; true executes the body then goes back to L0; false jumps to L1." class="flow-diagram">
<defs><marker id="flow-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" class="arrowhead"/></marker></defs>
<g class="flow-arrows" marker-end="url(#flow-arrow)"><path d="M120 49 V74"/><path d="M120 138 V172"/><path d="M180 106 H264 V230"/><path d="M120 219 V257 H24 V29 H64"/></g>
<rect class="flow-node" x="64" y="11" width="112" height="38" rx="6"/><text class="flow-label" x="120" y="34">L0: condition</text>
<path class="flow-node" d="M120 74 L180 106 L120 138 L60 106 Z"/><text class="flow-label" x="120" y="110">True?</text><text class="flow-small" x="126" y="158">yes</text><text class="flow-small" x="215" y="98">no</text>
<rect class="flow-node" x="61" y="172" width="118" height="47" rx="6"/><text class="flow-label" x="120" y="193">Execute body</text><text class="flow-small center" x="120" y="209">goto L0</text>
<rect class="flow-node exit" x="215" y="231" width="98" height="40" rx="6"/><text class="flow-label" x="264" y="254">L1: exit</text></svg></div><div class="diagram-pane"><h4>IR control structure</h4><pre><code>L0:
%t0 = x &lt; limit
ifFalse %t0 goto L1
    ... body ...
goto L0
L1:
    ... next statement ...</code></pre><p class="diagram-caption">The back edge returns to the condition, not directly to the body.</p></div></div><figcaption>Conceptual loop structure, simplified from the actual loops-and-branching example.</figcaption></figure>"""
    def stack_frame():
        slots=[("+8","Return address"),("0","Saved %rbp"),("−8","limit"),("−16","x"),("−24","%t0"),("−32","%t1"),("−40","%t2"),("−48","%t3"),("−56","%t4"),("−64","Alignment padding")]
        return '<figure class="case-figure engineering-figure"><div class="figure-title">Stack slots and register use</div><div class="diagram-grid two"><div class="diagram-pane"><h4>Actual 64-byte frame</h4><div class="stack-slots">'+''.join(f'<div class="stack-slot {("caller" if j<2 else "padding" if j==9 else "")}"><code>{e(off)}(%rbp)</code><span>{e(name)}</span></div>' for j,(off,name) in enumerate(slots))+'</div><p class="diagram-caption">%rsp = %rbp − 64 after frame allocation; each local slot holds 8 bytes.</p></div><div class="diagram-pane"><h4>Computing the loop condition</h4><div class="register-flow"><div class="register-input"><span>x</span><code>%rax</code></div><div class="register-input"><span>limit</span><code>%rcx</code></div><div class="register-step">cmpq %rcx, %rax <small>signed comparison flags</small></div><div class="register-step">setl %al → movzbq %al, %rax <small>normalize Boolean to 0 or 1</small></div><div class="register-step">store %rax → −24(%rbp) <small>%t0 is saved in its stack slot</small></div></div></div></div></figure>'
    def highlights():
        ex=examples["optimization_comparison"]["variants"]
        a,b=ex["unoptimized"]["metrics"],ex["optimized"]["metrics"]
        metric_names=[("astNodes","AST nodes"),("irInstructions","IR instructions"),("assemblyInstructions","Assembly instructions"),("stackFrameBytes","Frame allocation (bytes)")]
        out='<aside class="result-summary" aria-label="Measured optimization comparison"><div class="result-heading"><h3>Optimization example</h3><a href="#optimization_comparison">View comparison →</a></div><div class="result-grid">'
        for key,label in metric_names:
            out+=f'<div class="result-metric"><strong>{a[key]} <span>→</span> {b[key]}</strong><span>{e(label)}</span><div class="result-bars" aria-hidden="true"><i></i><i style="width:{b[key]/a[key]*100:.2f}%"></i></div></div>'
        return out+'</div></aside>'
    def tabs(id):
        labels=[("ir","IR"),("ast","AST"),("assembly","Assembly")]
        return '<div class="demo-tabs" role="tablist" aria-label="Generated representation">'+''.join(f'<button type="button" role="tab" id="{id}-tab-{key}" aria-controls="{id}-panel-{key}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}" data-view="{key}">{label}</button>' for i,(key,label) in enumerate(labels))+'</div>'
    def demo(id,comparison=False):
        ex=examples[id]; opt=ex["variants"]["optimized"]; raw=ex["variants"]["unoptimized"]
        title=e(ex["title"])
        out=f'<section class="compiler-demo" id="{id}" data-demo="{id}"><h3>{title}</h3><p>{e(ex["description"])}</p><p class="demo-note">Verified, precomputed compiler output · Linux x86-64</p><div class="demo-source"><div><h4>MiniLang source</h4>{code(ex["source"],"toy")}</div><div><h4>Verified output'+(' (both variants)' if comparison else '')+f'</h4>{code(opt["output"])}</div></div>'
        if not comparison:
            out+='<label class="mode-label">Optimization <select data-mode><option value="optimized">Enabled</option><option value="unoptimized">Disabled</option></select></label>'
        out+=tabs(id)
        for key in ("ir","ast","assembly"):
            out+=f'<div role="tabpanel" id="{id}-panel-{key}" aria-labelledby="{id}-tab-{key}" tabindex="0" data-panel="{key}"'+(' hidden' if key!="ir" else '')+'>'
            if comparison:
                out+=f'<div class="compare-code"><div><h4>Without optimization</h4>{code(raw[key],key)}</div><div><h4>With optimization</h4>{code(opt[key],key)}</div></div>'
            else:
                out+=f'<div data-variant="optimized">{code(opt[key],key)}</div><div data-variant="unoptimized" hidden>{code(raw[key],key)}</div>'
            out+='</div>'
        if comparison:
            out+='<h4>Static structural changes</h4><div class="case-table-wrap"><table class="case-table metrics"><thead><tr><th>Metric</th><th>Without</th><th>With</th></tr></thead><tbody>'
            for metric,label in [("astNodes","AST nodes"),("irInstructions","IR instructions (including labels)"),("assemblyInstructions","Emitted assembly instructions"),("stackFrameBytes","Aligned frame allocation (bytes)")]:
                out+=f'<tr><th scope="row">{label}</th><td>{raw["metrics"][metric]}</td><td>{opt["metrics"][metric]}</td></tr>'
            out+='</tbody></table></div><h4>What changed</h4><ul class="transform-list">'
            for t in ex["transformations"]:
                out+=f'<li><strong>{e(t["technique"])}</strong><code>{e(t["before"])}</code><span aria-hidden="true">→</span><code>{e(t["after"])}</code></li>'
            out+='</ul>'
        else: out+='<p class="demo-note">The final 3 is printed after the loop ends.</p>'
        label="Download comparison" if comparison else "Download example"
        return out+f'<a class="button" download href="{e(asset(("assets/" if (root/"assets"/(id+".zip")).is_file() else "")+id+".zip","../"))}">{label} (.zip)</a></section>'
    def render(s):
        # Keep original Markdown prose and code; handle tables and approved custom blocks.
        lines=s.splitlines(); output=[]; buf=[]; i=0
        def flush():
            if buf: output.append(markdown("\n".join(buf),"../"));buf.clear()
        while i<len(lines):
            line=lines[i]
            if line.startswith("```"):
                flush(); lang=line[3:]; i+=1; block=[]
                while i<len(lines) and not lines[i].startswith("```"):
                    block.append(lines[i]);i+=1
                if i==len(lines): raise ValueError("Unclosed case-study code")
                output.append(code("\n".join(block),lang));i+=1;continue
            if line.startswith("| ") and i+1<len(lines) and re.match(r"^\|[ :\-]+\|",lines[i+1]):
                flush(); rows=[[x.strip() for x in line.strip("|").split("|")]];i+=2
                while i<len(lines) and lines[i].startswith("| "):
                    rows.append([x.strip() for x in lines[i].strip("|").split("|")]);i+=1
                output.append(table(rows));continue
            if line.startswith(":::"):
                flush()
                if line==":::architecture": output.append(architecture())
                elif line==":::ast-transform": output.append(ast())
                elif line==":::compiler-examples": output.extend([demo("loops_and_branching"),demo("optimization_comparison",True)])
                else: raise ValueError(f"Unknown case-study block {line}")
            else: buf.append(line)
            i+=1
        flush(); return "".join(output)
    chunks=re.split(r"^## (\d+\. .+)$",item["body"],flags=re.M)
    sections=list(zip(chunks[1::2],chunks[2::2]))
    anchors=["overview","architecture","frontend","optimization","backend","demonstration","reflection"]
    out='<nav class="case-toc" aria-label="On this page"><h2>On this page</h2><ol>'+''.join(f'<li><a href="#{a}">{e(title.split(". ",1)[1])}</a></li>' for a,(title,_) in zip(anchors,sections))+'</ol></nav>'
    for a,(title,content) in zip(anchors,sections):
        out+=f'<section class="case-section" id="{a}"><h2>{e(title)}</h2>'
        body=content.strip()
        if a in ("overview","reflection"): out+=render(body)+(highlights() if a=="overview" else "")
        elif a=="architecture":
            before,after=body.split(":::architecture",1)
            out+=render(before)+architecture()+f'<details><summary>Class descriptions</summary>{render(after)}</details>'
        elif a=="demonstration":
            before,after=body.split(":::compiler-examples",1)
            out+=render(before)+demo("loops_and_branching")+demo("optimization_comparison",True)+f'<details><summary>Walk through the generated AST, IR and assembly</summary>{render(after)}</details>'
        else:
            first,sep,rest=body.partition("\n\n")
            # First block may be a heading; preserve one substantive paragraph on initial view.
            if first.startswith("### ") and sep:
                second,sep2,tail=rest.partition("\n\n"); first=first+"\n\n"+second;rest=tail
            visuals = language_spec()+precedence() if a=="frontend" else ast() if a=="optimization" else control_flow()+stack_frame() if a=="backend" else ""
            out+=render(first)+visuals+f'<details><summary>Implementation details and source excerpts</summary>{render(rest)}</details>'
        out+='</section>'
    return out
