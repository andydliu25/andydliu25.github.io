---
{
  "title": "MiniLang Compiler",
  "cover": "cover.png",
  "cover_alt": "MiniLang compiler playground",
  "cover_caption": "MiniLang source code and generated x86-64 assembly.",
  "date": "2026-07-01",
  "domain": "Computer Architecture & Systems",
  "summary": "Independent C++ compiler translating a custom signed 64-bit integer language into Linux x86-64 assembly.",
  "featured": true,
  "tags": [
    "C++17",
    "Compiler design",
    "x86-64",
    "System V AMD64"
  ],
  "layout": "minilang",
  "date_label": "July 2026",
  "links": [
    {
      "label": "Try MiniLang",
      "url": "https://andydliu25.github.io/MiniLang-Compiler/"
    },
    {
      "label": "View Source Code",
      "url": "https://github.com/andydliu25/MiniLang-Compiler"
    }
  ],
  "links_note": "The interactive playground was written by ChatGPT to make the compiler easier to use in a browser.",
  "project_meta": {
    "Context": "Independent project",
    "Role": "Compiler design and implementation",
    "Timeline": "July 2026 (completed)",
    "Tools": "C++17, GCC",
    "Status": "Compiler completed"
  }
}
---

## 1. Overview and motivation

Before starting this project, I had just completed UCLA coursework in C++, data structures, and x86 assembly. These courses repeatedly mentioned compilers without really discussing how they work internally. I figured that understanding compilers would help me better connect my knowledge of higher-level languages like C++ with assembly and computer architecture.

I hoped to create a working compiler with some of the functionality of modern compilers, though on a vastly smaller scale. I planned most of its current functionalities from the beginning, while others, such as specific optimization techniques, were developed progressively throughout the project.

MiniLang is a compiler written in C++ that translates a custom integer-based language into x86-64 assembly. It supports 64-bit integers, variable declarations and reassignment, arithmetic, comparisons, printing, branching, and while loops. I'm especially pleased that it supports branching and loops, as these were among the more advanced features in the context of my project.

The generated assembly uses GNU AT&T syntax and targets Linux x86-64 with the System V AMD64 calling convention.

## 2. Compiler architecture

I organized the compiler into separate stages to make the implementation easier to organize and debug. This structure also followed how I imagined a compiler would work: breaking down source text, interpreting its structure, checking it, simplifying it, and translating it into assembly.

The lexer breaks source text into tokens such as keywords, variable names, numbers, and operators. The parser checks the grammar and organizes those tokens into an abstract syntax tree (AST) representing statements, nesting, and operator precedence. The semantic analyzer uses a symbol table to check for duplicate declarations and undeclared variables.

The optimizer modifies the AST through constant folding, algebraic simplification, and constant-condition control-flow simplification. The IR generator then lowers the tree into three-address instructions, using temporaries for expressions and labels and jumps for control flow.

A structured IR builder converts those textual instructions into categorized objects with explicit fields. This gives the assembly generator a straightforward way to determine what operation each instruction represents and access its operands. Finally, the backend assigns stack storage and generates x86-64 assembly.

I originally generated IR instructions as strings because I wanted to observe the behavior of the IR more easily. The textual representation resembles pseudocode, which helped me understand how the AST is translated into simpler instructions. I later introduced structured IR to better support the assembly generator. While generating structured IR directly from the AST would have been possible, I retained the textual representation because it was useful for learning and inspecting the intermediate results.

:::architecture

| Class or structure | Main role |
| --- | --- |
| `Lexer` | Owns the source text and scanning position; supplies tokens on demand |
| `Token` | Stores a token type and its text |
| `Parser` | Owns a lexer and current token; constructs the AST |
| `Node` | Stores an AST node’s type, value, and child pointers |
| `Semantic` / `SymbolInfo` | Checks the AST using a symbol table |
| `Optimizer` | Simplifies the existing AST |
| `IRGenerator` | Produces textual instructions and manages temporary/label counters |
| `StructuredIRBuilder` / `IRInstruction` | Converts instruction strings into categorized objects |
| `AssemblyGenerator` | Owns a copy of structured IR and generates assembly |

The driver in `test.cpp` coordinates these stages. Semantic analysis, optimization, and IR generation operate on the same heap-allocated AST. Each `Node` owns its child nodes through recursive deletion, and the driver eventually deletes the root. The backend works from structured IR rather than the AST.

## 3. Frontend implementation

### Lexer

My lexer contains a set of predefined categories. The first character determines what category the next token should be. For different categories, there are different rules for what following characters are still considered part of the same token.

For an identifier, the first character must be a letter or underscore, and letters, digits, and underscores can follow. For numbers, only digits are allowed. Operators and punctuation are handled separately:

| Category | Rules |
| --- | --- |
| Identifier or keyword | Starts with a letter or underscore; continues with letters, digits, or underscores |
| Number | Starts with a digit and continues with digits only |
| Operator | Recognizes `+`, `-`, `*`, `/`, `%`, `=`, `<`, `>`, and `!`, with an additional check for two-character operators |
| Punctuation | Treats each `;`, `(`, `)`, `{`, `}`, or `,` as one token |

After the entire word has been collected, the lexer checks whether it is one of the keywords: `let`, `print`, `if`, `else`, or `while`. Otherwise, it is treated as an identifier. This prevents a name such as `letter` from being split just because its beginning looks like the keyword `let`.

It also looks ahead for two-character operators that contain an `=` sign, so it does not accidentally treat those characters as two distinct operators. After reading `=`, `!`, `<`, or `>`, it checks whether the next character is `=` and combines them if so. This allows `==`, `!=`, `<=`, and `>=`. A standalone `!` is rejected because logical negation is not supported.

The lexer stores the source text in `m_source` and uses `m_pos` to track where it is reading. Each call to `getToken()` skips whitespace and returns one token containing its type and original text. The parser requests the next token when needed, rather than receiving a complete token list at the beginning.

The implementation uses `getCategory()` to classify the first character, `TokenHelper()` to check which characters can follow, and `getTokenType()` to determine the completed token’s type. If it encounters an unsupported character, it reports an error. Once it reaches the end of the source, it returns an `EndOfFile` token.

Selected source from `Lexer::getToken()`:

```cpp
while (m_pos < m_source.size() &&
    TokenHelper(category, m_source.at(m_pos))) {
    token += m_source.at(m_pos);
    m_pos++;
}
```

### Parser: statements and syntax

There are again different kinds of statements to build, and each maps to a different tree structure. The parser checks the current token and chooses the corresponding parsing function, such as `parseLetStatement()`, `parseIfStatement()`, or `parseWhileStatement()`.

An `if` statement maps to a node with two required children—the condition and the then block—and an optional third child for the else block. A `while` statement has a condition and a body block. Each block contains its statements as children, so it can also contain nested branches and loops. Declarations and assignments store the variable name in the node and the right-hand expression as its child.

The parser uses `expect()` to rule out syntax issues where a particular token is required, such as `=` in a declaration or parentheses around a condition. If the required token is missing, it reports an error. It uses `matchType()` for optional parts such as `else`: if the token is present, it consumes it and continues parsing that part; otherwise, it leaves the current token unchanged.

At the program level, `parseProgram()` keeps parsing statements until it reaches `EndOfFile`, collecting them under a single program node.

Selected source from `parseIfStatement()`:

```cpp
ifNode->addChild(condition);
ifNode->addChild(thenBlock);

if (matchType(TokenType::Else)) {
    Node* elseBlock = parseBlockStatement();
    ifNode->addChild(elseBlock);
}
```

### Parser: expressions and precedence

The calling order of the expression-parsing functions is opposite to operator precedence. Lower-precedence functions call higher-precedence ones to build their operands first, which then allows the lower-precedence functions to combine those operands afterward.

The order is `parseComparison()` → `parseAddSub()` → `parseMulDiv()` → `parsePrimary()`. Comparisons have the lowest precedence, followed by addition and subtraction, then multiplication, division, and remainder. For example, when parsing `2 + 3 * 4`, the addition parser asks `parseMulDiv()` to build its right operand. This produces the entire `3 * 4` subtree before attaching it to the `+` node. The parser builds the structure; it does not calculate the result.

For longer arithmetic expressions, setting `left = root` allows an existing tree to become the child of another tree. For `10 - 3 + 2`, the parser first builds `10 - 3`. When it reaches `+ 2`, it creates a new `+` node with the previous tree as its left child and `2` as its right child. This produces `(10 - 3) + 2`, making operators at the same arithmetic precedence level group from left to right.

Selected source from `parseAddSub()`:

```cpp
Node* left = parseMulDiv();

while (m_current.m_type == TokenType::Plus ||
    m_current.m_type == TokenType::Minus) {
    std::string op = m_current.m_content;
    advance();
    Node* right = parseMulDiv();

    Node* root = new Node(NodeType::BinaryExpression, op);
    root->addChild(left);
    root->addChild(right);
    left = root;
}
```

`parsePrimary()` handles numbers, variables, and parenthesized expressions. When it encounters `(`, it calls `parseExpression()` recursively to handle the expression between the parentheses, then requires a closing `)`. The resulting subtree becomes one operand in the outer expression. This allows parentheses to override normal precedence without needing separate parenthesis nodes in the AST.

Unlike the arithmetic parsers, `parseComparison()` handles only one comparison at each expression level. Unparenthesized chains such as `a < b < c` are therefore rejected.

### Semantic analysis

This stage mainly checks whether variables are declared before they are used or assigned, whether they use themselves to initialize themselves, and whether there are duplicate declarations.

The analyzer keeps a symbol table using `std::unordered_map`, with variable names as the keys. It walks through the AST using `visit()`, which checks each node according to its type and recursively visits its children. Statements are checked in source order, so declaring a variable later does not make an earlier use valid.

For a declaration, it first checks whether the name already exists. If so, it reports a duplicate declaration. Otherwise, it checks the initializer before adding the new variable to the table. This order prevents a statement such as `let x = x + 1;` from passing: when the initializer is checked, `x` has not been registered yet.

Selected source from the declaration check:

```cpp
if (symbols.find(node->m_value) != symbols.end())
    throw std::runtime_error("Variable already declared");
else {
    visit(node->m_children[0]);
    symbols.emplace(node->m_value, SymbolInfo(true));
}
```

For assignments and variable expressions, it checks whether the name is already in the table. Assignment does not create another entry or calculate a new value; the analyzer only checks whether the operation is valid. The actual value is updated when the generated program runs.

The analyzer also checks conditions and all statements inside branches and loops, regardless of whether they will execute. It does not execute the loop or select a branch itself. Declarations inside blocks are explicitly rejected, so variables must be declared at the top level and can then be used or reassigned inside blocks.

Each symbol-table entry contains a `SymbolInfo` with an `initialized` flag. In the current implementation, every accepted declaration has an initializer, and the checks rely on whether the name exists in the table rather than reading this flag.

## 4. Optimization and correctness

I chose to optimize the AST rather than the IR because optimizing the IR would require dealing with temporary names and the relationships between separate instructions. With the AST, I could perform optimizations directly through node and subtree manipulation. This was a more intuitive approach for the scope of my compiler.

### Traversal and expression simplification

My optimizer works directly on the AST before IR generation. It uses children-first traversal so that the results of simplification can subsequently be used by parents to simplify themselves. At each node, it applies constant folding, algebraic simplification, and control-flow simplification in that order.

```cpp
for (Node* child : root->m_children) {
    optimize(child);
}

foldConstants(root);
simpAlg(root);
simpContFlow(root);
```

Constant folding performs calculations early to simplify the AST structure. It applies when both operands of a binary expression are number nodes. For example, in `2 + 3 * 4`, children-first traversal simplifies `3 * 4` into `12`, which then allows the parent to simplify `2 + 12` into `14`. Constant comparisons can also be folded into `1` or `0`.

The implementation converts the operands’ stored text into integers, calculates the result, and changes the existing binary node into a number node. It deletes the old operand nodes and clears their pointers from the child vector, avoiding dangling pointers and double deletion. Keeping the existing node also means its parent does not need a new pointer.

Algebraic simplification removes unnecessary operations using identities. This is especially useful for expressions involving variables, because it does not require knowing their values during compilation. The implemented rules include:

| Expression | Simplified result |
| --- | --- |
| `x + 0`, `0 + x` | `x` |
| `x - 0` | `x` |
| `x * 1`, `1 * x` | `x` |
| `x / 1` | `x` |
| `x * 0`, `0 * x` | `0`, when the discarded operand is a simple number or variable |

The restriction on multiplication by zero prevents simplification from removing a potentially failing expression. For example, replacing `(10 / x) * 0` with `0` could hide division by zero when `x` is zero.

When keeping one operand, the optimizer transfers that child’s type, value, and children into the existing parent node. It deletes the discarded subtree and the old child wrapper while preserving the retained children.

### Control-flow simplification

This transformation removes control-flow blocks in the AST that are never going to be reached, regardless of runtime changes. It applies when the condition has become a number node, including conditions simplified by constant folding.

For an `if` statement, a nonzero condition keeps the then block, while a zero condition keeps the else block if one exists. The optimizer replaces the existing `IfStatement` with the selected block and deletes the condition and unused subtree. If the condition is zero and there is no else block, it replaces the statement with an empty block.

For `while(0)`, the body will never execute, so the entire loop becomes an empty block. A constant-true loop must stay because it is meant to keep running. Replacing it with just its body would make the body execute only once, changing the program’s behavior. Conditions that remain runtime-dependent are left unchanged.

The optimizer uses empty blocks because they generate no IR instructions while allowing the parent’s child pointer to remain unchanged.

One consequence of children-first traversal is that the optimizer checks the body before removing an unreachable branch or loop. For example, `while(0) { print(10 / 0); }` still reports a constant division-by-zero error before the loop can be removed.

### Integer behavior

The final implementation uses signed 64-bit integer values. Addition, subtraction, and multiplication wrap modulo 2^64, matching the generated x86-64 operations. Constant division and remainder by zero, and the signed division overflow case of the minimum integer divided by `-1`, produce compilation errors. Corresponding runtime-dependent invalid divisions still trap through the processor rather than a custom language-level diagnostic. Out-of-range literals are rejected.

The optimizer currently does not track a variable’s value through assignments to replace later uses with constants.

## 5. IR and assembly backend

### Three-address IR generation

The generator uses temporary names to break long chains of binary AST expressions into instructions with at most one operation and two input operands. It also translates conditional statements and while loops into a fixed structure of condition checks, labels, and gotos.

For expressions, `emitExpr()` recursively processes the left and right children before emitting the parent operation. A number or variable simply returns its text. A binary expression emits an instruction into a new temporary, then returns that temporary’s name so the surrounding expression or statement can use it.

Selected source from `emitExpr()`:

```cpp
std::string left = emitExpr(node->m_children[0]);
std::string right = emitExpr(node->m_children[1]);
std::string temp = newTemp();

m_instructions.push_back(
    temp + " = " + left + " " + node->m_value + " " + right
);

return temp;
```

For example, assuming `a` and `b` were already declared, `let result = a + b * 2;` becomes:

```text
%t0 = b * 2
%t1 = a + %t0
result = %t1
```

The temporary names connect the instructions: `%t0` represents the multiplication result, which is then used by the addition. The declaration handler takes the final name returned by `emitExpr()` and emits the assignment to `result`. A print statement works similarly, but emits `print` followed by the returned name.

For an `if`/`else`, the generator emits an `ifFalse` jump to the else block and an unconditional jump after the then block to skip the else block. Without an else block, it only needs a conditional jump to the end.

For a while loop, it emits a start label before calculating the condition, a conditional jump to the exit, the body, and a backward jump to the start. Placing the label before the condition ensures that the condition is recalculated for every iteration.

The generator stores these instruction strings in order in `m_instructions`. Separate counters generate temporary names such as `%t0` and jump labels such as `L0`. The counters reset at the beginning of program generation, not inside individual statements, so nested branches and loops receive distinct labels.

### Structured IR

The structured IR builder processes each line of textual IR, assigns it an instruction kind, and saves its components separately within an `IRInstruction` struct. This structure makes it easier to translate into assembly because the backend can directly determine the operation, operands, and destination without parsing the instruction string again.

The instruction kinds are `Assign`, `Binary`, `Print`, `Label`, `Goto`, and `IfFalse`. Each uses the fields it needs. For example, `%t0 = x + 1` becomes a binary instruction with destination `%t0`, first operand `x`, operator `+`, and second operand `1`. A conditional jump instead stores its condition operand and target label.

```cpp
struct IRInstruction {
    IRKind kind = IRKind::Assign;
    std::string destination;
    std::string operand1;
    std::string op;
    std::string operand2;
    std::string label;
};
```

The builder trims surrounding whitespace and recognizes instructions through their prefixes, a trailing colon for labels, or the assignment separator. For assignments, it splits the right side into words: one word represents a simple assignment, while three represent a binary operation. It does not need to handle precedence because the IR generator has already broken nested expressions into separate instructions.

It also checks the expected formats and reports errors from instructions of the wrong format, such as a missing assignment operand. However, it does not verify whether jump targets exist.

The resulting instructions stay in their original order and are returned as a `std::vector<IRInstruction>` for assembly generation.

### Assembly backend: storage and calculations

I considered implementing register allocation, but given my other commitments, I chose to use fixed stack slots, which provide variables and temporary values with fixed locations for storing and retrieving information. Although this creates more memory accesses, it was a sufficient implementation to complete the compilation pipeline, leaving register allocation as something I could develop in the future.

Before generating instructions, the backend scans the structured IR and assigns each unique destination name an eight-byte stack slot. It stores the name-to-offset mapping in `m_stackOffsets`. Reassigning a variable reuses its existing slot rather than allocating another one. The total storage is rounded up to a multiple of 16 bytes and reserved in the function prologue.

The backend accesses these slots relative to the frame pointer, using addresses such as `-8(%rbp)`. For calculations, it follows a load–calculate–store approach: load the left operand into `%rax`, the right operand into `%rcx`, perform the operation, and store the result back into the destination’s slot. Immediate values are loaded directly, while variable and temporary values are retrieved from their stack addresses.

Addition, subtraction, and multiplication use `addq`, `subq`, and `imulq`. Signed division uses `cqto` to prepare the dividend in `%rdx:%rax`, followed by `idivq`. The quotient is left in `%rax`, while the remainder is left in `%rdx`. For remainder operations, the backend moves `%rdx` into `%rax` so it can reuse the same final storage step.

### Assembly backend: control flow and function calls

Beyond arithmetic, the backend also needs to handle comparisons, control flow, label names, jumps, returns, and correct stack pushing and popping. These pieces need to work together for the generated program to execute correctly.

For comparisons, the backend uses `cmpq` to set the CPU flags, then a corresponding `setcc` instruction to produce `1` or `0`. Signed comparisons use instructions such as `setl` and `setg`. Since these instructions only write one byte, `movzbq` clears the upper bits so the full result is exactly `0` or `1`.

Control flow follows the labels and jumps already arranged by the IR generator. Labels are emitted directly, unconditional jumps become `jmp`, and `ifFalse` loads its condition, compares it with zero, and uses `je` to jump when it is false. The backend does not need separate implementations of `if` and `while`, because both have already been translated into these simpler instructions.

Printing uses `printf` and follows the System V AMD64 calling convention. The backend puts the address of the format string `"%ld\n"` in `%rdi` and the integer value in `%rsi`. It also clears `%eax` to indicate that no vector registers are used for arguments. Variables and temporary values remain in stack slots, so later instructions do not depend on scratch registers surviving the call.

The function prologue saves the caller’s frame pointer, establishes `%rbp`, and reserves the aligned stack space. Keeping `%rsp` 16-byte aligned before calls is part of following the calling convention. At the end, the backend sets the return value to zero, uses `leave` to release the stack frame and restore the caller’s frame pointer, and executes `ret`. Restoring the stack ensures that `ret` reads the saved return address correctly.

The final output is x86-64 assembly in GNU AT&T syntax, written to `test.s` for assembly and linking.

Implementing the assembly backend also reinforced my understanding of concepts from CS 33, particularly register usage, stack management, CPU flags, and function calling conventions.

## 6. End-to-end demonstration

This code prints a value based on whether `x` is a multiple of 2. For even values, it prints `x + 10`; otherwise, it prints `x` itself. Each iteration increases `x` by one, and the program prints its final value after the loop.

The example demonstrates many of the compiler’s main features, including variable declaration and initialization, arithmetic and remainder, comparisons, a while loop, if/else branching, printing, and assignment. The initializer `1 + 2` also demonstrates constant folding, while the nested branch and loop show how control flow works together.

:::compiler-examples

### Source program

```text
let limit = 1 + 2;
let x = 0;

while(x < limit) {
    if(x % 2 == 0) {
        print(x + 10);
    } else {
        print(x);
    }

    x = x + 1;
}

print(x);
```

### Selected AST transformation

:::ast-transform

The declaration stays in place while its initializer becomes a single number node. Conditions involving variables remain runtime calculations.

### Actual generated IR

```text
limit = 3
x = 0
L0:
%t0 = x < limit
ifFalse %t0 goto L1
%t1 = x % 2
%t2 = %t1 == 0
ifFalse %t2 goto L2
%t3 = x + 10
print %t3
goto L3
L2:
print x
L3:
%t4 = x + 1
x = %t4
goto L0
L1:
print x
```

| Label | Purpose |
| --- | --- |
| `L0` | Recalculate the loop condition |
| `L1` | Exit the loop and print the final `x` |
| `L2` | Enter the else block |
| `L3` | Rejoin both branches before incrementing `x` |

### Selected generated assembly

The instructions below are from the generated loop condition. Comments have been added for explanation.

```asm
L0:
    movq -16(%rbp), %rax   # x
    movq -8(%rbp), %rcx    # limit
    cmpq %rcx, %rax
    setl %al
    movzbq %al, %rax
    movq %rax, -24(%rbp)   # save %t0

    movq -24(%rbp), %rax   # read %t0
    cmpq $0, %rax
    je L1                 # exit when false
```

This excerpt demonstrates stack storage, signed comparison, Boolean normalization, and conditional branching.

### Verified output

The source was compiled through the pipeline, and its generated assembly was assembled and linked with GCC on Linux x86-64. The resulting executable produced:

```text
10
1
12
3
```

## 7. Verification, limitations, and reflection

### Verification

I tested the compiler incrementally as I implemented each stage and added language features. For the example shown here, the compiler generated assembly that was assembled, linked, and executed, and its output matched the expected result. This demonstrates the pipeline working end to end, including arithmetic, comparisons, branching, loops, and printing.

### Limitations and future directions

The compiler currently supports one signed 64-bit integer type, with top-level declarations and no block-local scopes. It generates one `main` function, stores variables and temporaries in stack slots, and takes its source from a string embedded in the driver.

The directions I would most like to explore are variable scoping, register allocation, different data types including strings, and user-defined functions. Scoping would allow local and global variables with clearer lifetime and visibility rules. Register allocation would reduce unnecessary memory loads and stores, while additional types and functions would allow programs with more functionalities.

### Reflection

The workflow of the compiler became much clearer as I went through building it. The most challenging parts were recursively building the AST and using temporary variable names in the IR generator, because these design choices were not that intuitive to me at first.

Working through them helped me understand how nested source expressions become a tree, and how that tree can then become a sequence of simple instructions. The project connected the C++, data structures, and assembly I had learned into a working compilation pipeline.
