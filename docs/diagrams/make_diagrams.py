"""Render the City Library Management System diagrams with Graphviz.

Usage:
    python3 make_diagrams.py [output_dir]

Needs only the Python standard library and the Graphviz `dot` command
(https://graphviz.org/download/). Writes architecture.png, class_diagram.png,
data_model.png, menu_loop_flow.png and issue_return_flow.png into output_dir,
which defaults to the folder this script is in.
Every diagram describes library_management.py as it is written.
"""
import struct
import subprocess
import sys
from pathlib import Path

MIN_WIDTH = 1600  # px

# One palette for every diagram
INK = "#1F2D3D"
MUTED = "#5B6B7C"
EDGE = "#4A5A6A"
BLUE = "#E6EFFA"
BLUE_LINE = "#3D6FA8"
GREEN = "#E5F4EA"
GREEN_LINE = "#3C8A57"
AMBER = "#FFF3DC"
AMBER_LINE = "#B7832F"
RED = "#FCE8E6"
RED_LINE = "#B0413E"
GREY = "#F2F4F7"
GREY_LINE = "#8A96A3"

FONT = "Helvetica"
MONO = "Menlo"

COMMON = f"""
  graph [bgcolor="white", fontname="{FONT}", fontcolor="{INK}", fontsize=22,
         labelloc=t, pad=0.4, nodesep=0.45, ranksep=0.55];
  node  [fontname="{FONT}", fontcolor="{INK}", fontsize=15, style="rounded,filled",
         shape=box, penwidth=1.6, margin="0.22,0.12"];
  edge  [fontname="{FONT}", fontcolor="{MUTED}", fontsize=13, color="{EDGE}", penwidth=1.4,
         arrowsize=0.8];
"""


def title(text, sub):
    return (f'<<FONT POINT-SIZE="26"><B>{text}</B></FONT><BR/>'
            f'<FONT POINT-SIZE="15" COLOR="{MUTED}">{sub}</FONT><BR/> >')


ARCHITECTURE = f"""
digraph architecture {{
  {COMMON}
  rankdir=TB; compound=true; ranksep=0.6; nodesep=0.5;
  label={title("Architecture", "library_management.py: one module, Python standard library only")};

  user [label="Librarian at the terminal", fillcolor="{GREY}", color="{GREY_LINE}"];
  out  [label="stdout\\nprint() messages and tables", fillcolor="{GREY}", color="{GREY_LINE}"];

  subgraph cluster_entry {{
    label="Entry points"; style="rounded,dashed"; color="{GREY_LINE}"; fontsize=17;
    demo [label="Scripted demo\\nmodule-level calls on sample data;\\nruns with python3 library_management.py",
          fillcolor="{AMBER}", color="{AMBER_LINE}"];
    menu [label="menu()\\nwhile True loop: 12 options, 0 = exit\\n(uncomment the last line to enable)",
          fillcolor="{AMBER}", color="{AMBER_LINE}"];
  }}

  subgraph cluster_ops {{
    label="Functions (each one prints its own result)"; style="rounded,dashed"; color="{GREY_LINE}"; fontsize=17;
    records [label="Records\\nadd_book(), add_member()\\nwrite books / members,\\nbump the ID counters", fillcolor="{BLUE}", color="{BLUE_LINE}"];
    circ    [label="Circulation (validated)\\nissue(), ret()\\nupdate books + members,\\nappend to log", fillcolor="{BLUE}", color="{BLUE_LINE}"];
    search  [label="Search\\nfind_by_title()\\nfind_by_author()\\nread books", fillcolor="{BLUE}", color="{BLUE_LINE}"];
    reports [label="Reports\\navailable_in_genre()\\nwho_borrowed(), popular_genre()\\nread books, members, log", fillcolor="{BLUE}", color="{BLUE_LINE}"];
    display [label="Display\\nshow_books(), show_members(),\\nsummary()\\nread books, members, log", fillcolor="{BLUE}", color="{BLUE_LINE}"];
    {{rank=same; records; circ; search;}}
    {{rank=same; reports; display;}}
    records -> reports [style=invis]; circ -> display [style=invis];
  }}

  subgraph cluster_state {{
    label="In-memory state (module globals, lost when the program exits)"; style="rounded,dashed"; color="{GREY_LINE}"; fontsize=17;
    books    [label="books\\ndict: book ID -> record", fillcolor="{GREEN}", color="{GREEN_LINE}"];
    members  [label="members\\ndict: member ID -> record", fillcolor="{GREEN}", color="{GREEN_LINE}"];
    log      [label="log\\nlist of issue / return entries", fillcolor="{GREEN}", color="{GREEN_LINE}"];
    counters [label="bk_id, mem_id\\nID counters", fillcolor="{GREEN}", color="{GREEN_LINE}"];
    {{rank=same; books; members;}}
    {{rank=same; log; counters;}}
    books -> log [style=invis]; members -> counters [style=invis];
  }}

  user -> menu [label="  input()"];
  out -> user [label="  reads", style=dashed];
  {{rank=same; user; out;}}
  demo -> circ [lhead=cluster_ops, label="  fixed calls"];
  menu -> circ [lhead=cluster_ops, label="  if / elif on choice"];
  display -> members [ltail=cluster_ops, lhead=cluster_state, label="  read / write"];
}}
"""


def rows(*cells):
    return "".join(f'<TR><TD ALIGN="LEFT" BALIGN="LEFT">{c}</TD></TR>' for c in cells)


def uml(name, stereo, attrs, ops=None, fill=BLUE, line=BLUE_LINE):
    head = (f'<TR><TD BGCOLOR="{line}"><FONT COLOR="white" POINT-SIZE="13">&laquo;{stereo}&raquo;</FONT><BR/>'
            f'<FONT COLOR="white" POINT-SIZE="18"><B>{name}</B></FONT></TD></TR>')
    body = f'<TR><TD ALIGN="LEFT" BALIGN="LEFT" BGCOLOR="{fill}"><FONT FACE="{MONO}" POINT-SIZE="14">' + \
        "<BR/>".join(attrs) + "</FONT></TD></TR>"
    if ops:
        body += f'<TR><TD ALIGN="LEFT" BALIGN="LEFT" BGCOLOR="white"><FONT FACE="{MONO}" POINT-SIZE="14">' + \
            "<BR/>".join(ops) + "</FONT></TD></TR>"
    return (f'<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="9" COLOR="{line}">'
            f"{head}{body}</TABLE>>")


CLASS_DIAGRAM = f"""
digraph class_diagram {{
  {COMMON}
  rankdir=TB;
  node [shape=plain, style=""];
  label={title("Class-style diagram", "The code has no classes: each box is the shape of a dict record, plus the module that owns them")};

  module [label={uml("library_management", "module", [
      "books: dict[str, Book]", "members: dict[str, Member]", "log: list[LogEntry]",
      "bk_id: int = 1", "mem_id: int = 1"], [
      "add_book(title, author, genre) -&gt; str",
      "add_member(name, age, phone) -&gt; str",
      "issue(mid, bid)", "ret(mid, bid)",
      "find_by_title(word)", "find_by_author(word)",
      "available_in_genre(g)", "who_borrowed()", "popular_genre()",
      "show_books()", "show_members()", "summary()", "menu()"], fill=AMBER, line=AMBER_LINE)}];

  book [label={uml("Book", "dict value in books", [
      "key: &quot;BK001&quot;, &quot;BK002&quot;, ...", "title: str", "author: str", "genre: str",
      "status: &quot;Available&quot; | &quot;Issued&quot;"])}];

  member [label={uml("Member", "dict value in members", [
      "key: &quot;M001&quot;, &quot;M002&quot;, ...", "name: str", "age: int", "phone: str",
      "books: list[str]  (book IDs)"])}];

  entry [label={uml("LogEntry", "dict item in log", [
      "member: str  (member ID)", "book: str  (book ID)",
      "type: &quot;issue&quot; | &quot;return&quot;"], fill=GREEN, line=GREEN_LINE)}];

  module -> member [arrowtail=diamond, dir=back, label="  members  0..*", color="{AMBER_LINE}"];
  module -> book   [arrowtail=diamond, dir=back, label="  books  0..*", color="{AMBER_LINE}"];
  module -> entry  [arrowtail=diamond, dir=back, label="  log  0..*", color="{AMBER_LINE}"];
  member -> book   [label="currently holds  0..*", style=dashed, minlen=3];
  member -> entry  [dir=back, arrowtail=normal, label="  refers to  1", style=dashed];
  book -> entry    [dir=back, arrowtail=normal, label="  refers to  1", style=dashed];
  {{rank=same; member; book;}}
}}
"""


def table(name, header, lines, fill, line):
    head = (f'<TR><TD COLSPAN="2" BGCOLOR="{line}"><FONT COLOR="white" POINT-SIZE="18"><B>{name}</B></FONT>'
            f'<BR/><FONT COLOR="white" POINT-SIZE="13">{header}</FONT></TD></TR>')
    body = ""
    for i, (k, v) in enumerate(lines):
        bg = fill if i % 2 == 0 else "white"
        kp = f' PORT="{k}_k"' if k.isalnum() else ""
        vp = f' PORT="{k}_v"' if k.isalnum() else ""
        body += (f'<TR><TD ALIGN="LEFT" BGCOLOR="{bg}"{kp}><FONT FACE="{MONO}" POINT-SIZE="14"><B>{k}</B></FONT></TD>'
                 f'<TD ALIGN="LEFT" BGCOLOR="{bg}"{vp}><FONT FACE="{MONO}" POINT-SIZE="14">{v}</FONT></TD></TR>')
    return (f'<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="8" COLOR="{line}">'
            f"{head}{body}</TABLE>>")


# State after the scripted demo finishes (matches sample_output.txt). Phone numbers are left out on purpose.
DATA_MODEL = f"""
digraph data_model {{
  {COMMON}
  rankdir=LR; ranksep=1.2;
  node [shape=plain, style=""];
  label={title("Data model", "What the three structures hold after the scripted demo (phone numbers omitted)")};

  members [label={table("members", "dict: member ID -&gt; record", [
      ("M001", "name: Aarav Sharma, age: 22, books: [BK004]"),
      ("M002", "name: Priya Patel, age: 28, books: [BK003]"),
      ("M003", "name: Rohan Gupta, age: 35, books: [BK005]"),
      ("M004", "name: Sneha Iyer, age: 24, books: [BK002]")], BLUE, BLUE_LINE)}];

  books [label={table("books", "dict: book ID -&gt; record", [
      ("BK001", "The God of Small Things | Fiction | Available"),
      ("BK002", "Train to Pakistan | Historical Fiction | Issued"),
      ("BK003", "The White Tiger | Fiction | Issued"),
      ("BK004", "Wings of Fire | Autobiography | Issued"),
      ("BK005", "2 States | Romance | Issued")], GREEN, GREEN_LINE)}];

  log [label={table("log", "list, append-only, in order", [
      ("[0]", "issue  M001 BK001"), ("[1]", "issue  M001 BK004"), ("[2]", "issue  M002 BK003"),
      ("[3]", "issue  M003 BK005"), ("[4]", "issue  M004 BK002"), ("[5]", "return M001 BK001")],
      AMBER, AMBER_LINE)}];

  members:M001_v:e -> books:BK004_k:w [label="books list holds IDs"];
  members:M002_v:e -> books:BK003_k:w; members:M003_v:e -> books:BK005_k:w; members:M004_v:e -> books:BK002_k:w;
  log:e -> books:s [style=dashed, label="genre looked up\\nfor popular_genre()"];
  {{rank=same; members; log;}}
  {{rank=same; books; note;}}

  note [shape=note, style=filled, fillcolor="{GREY}", color="{GREY_LINE}", fontsize=14,
        label="Rejected attempts (already issued, unknown member,\\nwrong return) return early and add nothing to log.\\nFinal summary: 5 books (1 available, 4 issued),\\n4 members, 6 transactions."];
  log -> note [style=invis];
}}
"""

MENU_FLOW = f"""
digraph menu_loop_flow {{
  {COMMON}
  rankdir=LR; ranksep=0.7; nodesep=0.3;
  label={title("The menu loop", "menu(): read a choice, dispatch with if / elif, repeat until 0")};

  start [label="menu() called", shape=oval, fillcolor="{GREY}", color="{GREY_LINE}"];
  show  [label="Print the menu\\n(options 1-12, 0 = Exit)", fillcolor="{AMBER}", color="{AMBER_LINE}"];
  read  [label="choice = input(...).strip()", fillcolor="{AMBER}", color="{AMBER_LINE}"];
  which [label="choice?", shape=diamond, style=filled, fillcolor="white", color="{INK}", margin="0.05,0.05"];
  {{rank=same; start; show; read;}}
  start -> show -> read;

  circ  [label="3 / 4: ask Member ID, Book ID\\nissue() / ret()", fillcolor="{BLUE}", color="{BLUE_LINE}"];
  find  [label="5 / 6 / 7: ask a word or genre\\nfind_by_title(), find_by_author(),\\navailable_in_genre()", fillcolor="{BLUE}", color="{BLUE_LINE}"];
  rep   [label="8 to 12: no input\\nwho_borrowed(), popular_genre(),\\nshow_books(), show_members(),\\nsummary()", fillcolor="{BLUE}", color="{BLUE_LINE}"];
  bad   [label="anything else\\n\\"!! Invalid choice, try again\\"", fillcolor="{RED}", color="{RED_LINE}"];
  add   [label="1 / 2: ask Title, Author, Genre\\nor Name, Age, Phone\\nadd_book() / add_member()", fillcolor="{BLUE}", color="{BLUE_LINE}"];
  bye   [label="0: print \\"Bye!\\"\\nbreak", fillcolor="{GREEN}", color="{GREEN_LINE}"];
  stop  [label="Loop ends", shape=oval, fillcolor="{GREY}", color="{GREY_LINE}"];
  crash [label="Non-numeric age in option 2:\\nint(age) raises ValueError,\\nnot caught, program stops", fillcolor="{RED}", color="{RED_LINE}", style="rounded,filled,dashed"];
  loop  [label="back to the top\\nof while True", shape=box, style="rounded,dashed", color="{GREY_LINE}", fontcolor="{MUTED}", fillcolor="white"];

  read -> which;
  which -> circ; which -> find; which -> rep; which -> bad; which -> add; which -> bye;
  add -> crash [style=dashed, color="{RED_LINE}", fontcolor="{RED_LINE}"];
  bye -> stop;
  circ -> loop; find -> loop; rep -> loop; bad -> loop; add -> loop;
  {{rank=same; circ; find; rep; bad; add; bye;}}
  loop -> show [constraint=false, color="{MUTED}"];
  {{rank=same; crash; loop; stop;}}
}}
"""

ISSUE_RETURN_FLOW = f"""
digraph issue_return_flow {{
  {COMMON}
  rankdir=TB;
  nodesep=0.35;
  label={title("Issue and return with validation", "Each check prints a message and returns early; state changes only after every check passes")};
  node [fillcolor="white"];

  subgraph cluster_issue {{
    label="issue(mid, bid)"; fontsize=19; style="rounded"; color="{BLUE_LINE}"; penwidth=1.6;
    i1 [label="mid in members?", shape=diamond, style=filled, color="{INK}", margin="0.05,0.05"];
    i2 [label="bid in books?", shape=diamond, style=filled, color="{INK}", margin="0.05,0.05"];
    i3 [label="status ==\\n\\"Available\\"?", shape=diamond, style=filled, color="{INK}", margin="0.05,0.05"];
    i4 [label="status = \\"Issued\\"\\nappend bid to member's books\\nlog.append(type \\"issue\\")\\nprint \\"-> Issued ...\\"", fillcolor="{GREEN}", color="{GREEN_LINE}"];
    ie1 [label="!! Member {{mid}} not found", fillcolor="{RED}", color="{RED_LINE}"];
    ie2 [label="!! Book {{bid}} not found", fillcolor="{RED}", color="{RED_LINE}"];
    ie3 [label="!! '{{title}}' is already issued", fillcolor="{RED}", color="{RED_LINE}"];
    i1 -> i2 [label=" yes"]; i2 -> i3 [label=" yes"]; i3 -> i4 [label=" yes"];
    i1 -> ie1 [label=" no"]; i2 -> ie2 [label=" no"]; i3 -> ie3 [label=" no"];
    {{rank=same; i1; ie1;}} {{rank=same; i2; ie2;}} {{rank=same; i3; ie3;}}
  }}

  subgraph cluster_ret {{
    label="ret(mid, bid)"; fontsize=19; style="rounded"; color="{BLUE_LINE}"; penwidth=1.6;
    r1 [label="mid in members?", shape=diamond, style=filled, color="{INK}", margin="0.05,0.05"];
    r2 [label="bid in books?", shape=diamond, style=filled, color="{INK}", margin="0.05,0.05"];
    r3 [label="bid in this\\nmember's books?", shape=diamond, style=filled, color="{INK}", margin="0.05,0.05"];
    r4 [label="status = \\"Available\\"\\nremove bid from member's books\\nlog.append(type \\"return\\")\\nprint \\"<- Returned ...\\"", fillcolor="{GREEN}", color="{GREEN_LINE}"];
    re1 [label="!! Member {{mid}} not found", fillcolor="{RED}", color="{RED_LINE}"];
    re2 [label="!! Book {{bid}} not found", fillcolor="{RED}", color="{RED_LINE}"];
    re3 [label="!! {{name}} doesn't have '{{title}}'", fillcolor="{RED}", color="{RED_LINE}"];
    r1 -> r2 [label=" yes"]; r2 -> r3 [label=" yes"]; r3 -> r4 [label=" yes"];
    r1 -> re1 [label=" no"]; r2 -> re2 [label=" no"]; r3 -> re3 [label=" no"];
    {{rank=same; r1; re1;}} {{rank=same; r2; re2;}} {{rank=same; r3; re3;}}
  }}
}}
"""

DIAGRAMS = {
    "architecture": ARCHITECTURE,
    "class_diagram": CLASS_DIAGRAM,
    "data_model": DATA_MODEL,
    "menu_loop_flow": MENU_FLOW,
    "issue_return_flow": ISSUE_RETURN_FLOW,
}


def png_width(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">I", head[16:20])[0]


def render(name, source, out_dir):
    png_file = out_dir / f"{name}.png"
    dpi = 200
    for _ in range(3):
        subprocess.run(["dot", f"-Gdpi={dpi}", "-Tpng", "-o", str(png_file)],
                       input=source.strip().encode("utf-8"), check=True)
        width = png_width(png_file)
        if width >= MIN_WIDTH:
            break
        dpi = int(dpi * MIN_WIDTH / width) + 10
    print(f"{png_file.name}: {width} px wide (dpi {dpi})")


def main():
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, source in DIAGRAMS.items():
        render(name, source, out_dir)


if __name__ == "__main__":
    main()
