import ast,json,sys,pathlib,tokenize
event=json.load(sys.stdin)
p=pathlib.Path(event.get("tool_input",{}).get("file_path",""))
if p.suffix.lower()==".py" and p.is_file() and p.stat().st_size<2000000:
    try:
        with tokenize.open(p) as src: ast.parse(src.read(),filename=str(p))
    except (SyntaxError,UnicodeError) as err:
        print(f"Check Python syntax in {p}: {err}",file=sys.stderr)
        sys.exit(2)
