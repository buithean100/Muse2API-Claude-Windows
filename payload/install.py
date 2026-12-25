import urllib.error
import sys,os,shutil,time,json,subprocess as sp,uuid,tempfile,re,secrets,urllib.request,winreg,msvcrt,socket
from pathlib import Path as P
from datetime import datetime
bundle=P(__file__).parent
mode=os.environ.get("M2MODE","").lower()
if mode not in ("","--verify","--self-test","--silent","--chat-test","--drives"): sys.exit("Use --verify, --self-test, --silent, --chat-test or --drives")
test=mode=="--self-test"
verify=mode in ("--verify","--chat-test")
silent=mode=="--silent" or os.getenv("MUSE2API_NONINTERACTIVE")=="1"
home=bundle/"lab" if test else P.home()
local=home/"Local" if test else P(os.environ["LOCALAPPDATA"])
roam=home/"Roaming" if test else P(os.environ["APPDATA"])
root=home/"muse2api"
if not test and not (root/"pyproject.toml").exists():
    for alt in (P(os.environ["M2SELF"]).parent,P("C:/muse2api"),P("D:/muse2api")):
        if (alt/"muse_mcp_server.py").exists() and (alt/"pyproject.toml").exists(): root=alt;break
cc=home/".claude"
py=root/".venv/Scripts/python.exe"
stamp=datetime.now().strftime("%Y%m%d-%H%M%S-%f")
back=root/"setup-backups"/stamp
changed=[]
warnings=[]
labels = ["Triển khai Muse2API và bộ kết nối Claude",
          "Kiểm tra Git, Node.js, trình duyệt và Claude",
          "Cài môi trường Python và kiểm tra thư viện",
          "Thiết lập trình duyệt và khóa API",
          "Tài khoản Muse, MCP, Skills, Hooks và context 200K",
          "Kiểm tra Gateway, MCP và Claude Code",
          "Mở Claude Desktop và kiểm tra cửa sổ"]
if silent:labels[6]="Cấu hình thư mục dự án"
states={}
current=0
def paint(text,color=7):
    if not sys.stdout.isatty():
        print(text,flush=True)
        return
    import ctypes as ct
    kernel=ct.windll.kernel32
    kernel.GetStdHandle.restype=ct.c_void_p
    h=ct.c_void_p(kernel.GetStdHandle(-11))
    buf=(ct.c_short*11)()
    ok=kernel.GetConsoleScreenBufferInfo(h,ct.byref(buf))
    if ok:kernel.SetConsoleTextAttribute(h,(buf[4]&0xf0)|color)
    try: print(text,flush=True)
    finally:
        if ok:kernel.SetConsoleTextAttribute(h,buf[4])
def badge(ok,title):
    paint(("  ☑  PASS   " if ok else "  ✘  LỖI    ")+title,10 if ok else 12)
def end_step():
    if current:
        states.setdefault(current,True)
        badge(states[current],f"{current}/7  {labels[current-1]}")
def show(s):
    global current
    if re.match(r"^[1-7]/7 ",s):
        end_step()
        current=int(s[0])
        paint(f"\n  ▶  {current}/7  {labels[current-1]}",11)
    elif s.startswith(("WARNING:", "FAILED:")):
        if current:states[current]=False
        badge(False,s.split(":",1)[1].strip())
    elif s.startswith(("MCP stdio","Muse chat verified","Claude Code ->","Claude Desktop window detected","PASS: clean")):
        badge(True,s.removeprefix("PASS: "))
    elif s.startswith("Gateway + models"):
        badge(True,"Gateway, danh sách model và bộ đếm token")
        badge(s.endswith("True"),"Tài khoản Muse đang hoạt động" if s.endswith("True") else "Chưa có tài khoản Muse hoạt động")
    elif not s.startswith("PASS:"):print("     "+s,flush=True)
def summary(code):
    if mode=="--drives":
        badge(not code,"Cấu hình /muse-files")
        return
    if code and current and code!=2:states[current]=False
    end_step()
    paint("\n  =====================================================",11)
    paint("             KẾT QUẢ KIỂM TRA" if verify or test else "              KẾT QUẢ CÀI ĐẶT MUSE2API",11)
    if not verify and not test:
        badge(True,"WinGet")
        badge(True,"Python "+sys.version.split()[0])
        for n,title in enumerate(labels,1):
            if n in states:badge(states[n],f"{n}/7  {title}")
            else:paint(f"  -  CHƯA CHẠY  {n}/7  {title}",8)
    elif test:badge(not code,"Kiểm thử bộ cài trong thư mục tạm")
    else:
        for n in states:badge(states[n],labels[n-1])
    if code:
        paint(f"\n  ✘  CHƯA HOÀN TẤT  |  Mã lỗi {code}",12)
        for msg in warnings:paint("     "+msg,12)
    else:
        paint("\n  ☑  "+("KIỂM TRA THÀNH CÔNG" if test or verify else "CÀI ĐẶT THÀNH CÔNG  ·  7/7"),10)
    if not (verify or test):print("  Nhật ký:",root/"setup.log")
    paint("  =====================================================",11)


def note(s):
    show(s)
    if not (test or verify) and root.is_dir():
        with (root/"setup.log").open("a",encoding="utf8") as f:f.write(str(datetime.now())+" "+s+"\n")
def warn(s):
    warnings.append(s);note("WARNING: "+s)
def write(p,data):
    if isinstance(data,str):data=data.encode("utf8")
    if p.is_file() and p.read_bytes()==data:return
    if p.exists():
        dest=back/p.drive.rstrip(":")/str(p.relative_to(p.anchor))
        dest.parent.mkdir(parents=True,exist_ok=True)
        if not dest.exists():shutil.copy2(p,dest)
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_name(p.name+"."+stamp+".tmp")
    tmp.write_bytes(data);os.replace(tmp,p);changed.append(p)
def read(p):
    obj=json.loads(p.read_text(encoding="utf-8-sig")) if p.is_file() and p.stat().st_size else {}
    if not isinstance(obj,dict):raise ValueError("Invalid JSON object in "+str(p))
    return obj
def save(p,obj):
    if not p.exists() or read(p)!=obj:write(p,json.dumps(obj,ensure_ascii=False,indent=2)+"\n")
def run(args,**kw):
    return sp.run([str(x) for x in args],check=True,**kw)
def ps(code):
    return run(["powershell.exe","-NoProfile","-NonInteractive","-Command",code],capture_output=True,text=True).stdout.strip()
def desktop_open():
    return bool(ps("Get-Process -ErrorAction Stop | Where-Object { $_.ProcessName -eq 'Claude' -and $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle } | Select-Object -First 1 -ExpandProperty Id"))
def refresh():
    for hive,key in [(winreg.HKEY_LOCAL_MACHINE,r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),(winreg.HKEY_CURRENT_USER,"Environment")]:
        with winreg.OpenKey(hive,key) as k:
            try:os.environ["PATH"]+=";"+os.path.expandvars(winreg.QueryValueEx(k,"Path")[0])
            except FileNotFoundError:pass
def ensure(package,user=True):
    winget=os.getenv("M2WINGET") or shutil.which("winget")
    if not winget:warn("winget missing: "+package);return
    args=[winget,"install","-e","--id",package,"--source","winget","--silent","--disable-interactivity"]
    if user:args+=["--scope","user"]
    failed=sp.call(args)
    if failed and user and not shutil.which({"Git.Git":"git","GitHub.cli":"gh","GLab.GLab":"glab"}.get(package,package)):failed=sp.call(args[:-2])
    if failed:warn("Check installation or Windows approval for "+package)
    refresh()
def browser():
    for base in [local,P(os.environ["ProgramFiles"]),P(os.environ.get("ProgramFiles(x86)",os.environ["ProgramFiles"]))]:
        for rel in ["Google/Chrome/Application/chrome.exe","Microsoft/Edge/Application/msedge.exe"]:
            if (base/rel).exists():return base/rel
def cli():
    files=list((local/"Claude-3p/claude-code").glob("*/*/claude.exe"))
    if files:return max(files,key=lambda p:p.stat().st_mtime)
    return shutil.which("claude.exe")
file_skill=P("skills/muse-files/SKILL.md")
drive_state=root/"muse-files.json"

def windows_drives():
    """Enumerate letters without opening files or probing network share contents."""
    import ctypes
    kernel=ctypes.windll.kernel32
    mask=kernel.GetLogicalDrives()
    return {chr(65+i):kernel.GetDriveTypeW(chr(65+i)+":\\")
            for i in range(26) if mask & (1<<i)}

def select_drives(answer,drives):
    # GetDriveTypeW: removable, fixed, network, optical, RAM disk.
    answer=answer.strip().upper()
    if not answer:return None
    if answer=="NONE":return []
    if answer=="ALL":return [k for k,v in drives.items() if v in (2,3,6)]
    parts=re.split(r"[,;\s]+",answer)
    if not all(re.fullmatch("[A-Z]:?",x) and drives.get(x[0]) in (2,3,4,5,6) for x in parts):
        raise ValueError("Invalid drive list")
    return list(dict.fromkeys(x[0] for x in parts))

def ask_drives():
    if silent or not sys.stdin.isatty():
        if mode=="--drives":raise RuntimeError("Run --drives in an interactive Windows terminal")
        return None
    drives=windows_drives()
    local_letters=select_drives("ALL",drives)
    paint("\n  /muse-files  |  Quyền tìm và sửa tệp trong mọi dự án Claude Code",11)
    print("  Ổ cục bộ và USB (ALL):",", ".join(local_letters) or "—")
    other=[k for k,v in drives.items() if v in (4,5)]
    if other:print("  Ổ mạng / quang (chọn riêng bằng chữ cái):",", ".join(other))
    print("  Claude có thể gửi nội dung đã đọc tới Muse. Quyền áp dụng theo ký tự ổ,")
    print("  kể cả khi đổi USB. Chỉ chọn ổ được phép chia sẻ. Giữ nguyên chế độ xác nhận.")
    print("  ALL = tất cả ổ cục bộ hiện tại | C,D = chọn ổ | Enter = giữ nguyên")
    print("  NONE = gỡ các ổ do bộ cài thêm. Lựa chọn mới thay thế lựa chọn cũ.")
    while True:
        try:return select_drives(input("  Chọn ổ: "),drives)
        except EOFError:return None
        except ValueError:paint("  Hãy nhập ALL, NONE, Enter hoặc các chữ cái đang có.",14)

def configure_files(choice):
    path=cc/"settings.json"
    obj=read(path)
    perms=obj.get("permissions",{})
    if not isinstance(perms,dict):raise ValueError("Invalid permissions in Claude settings")
    dirs=perms.get("additionalDirectories",[])
    if not isinstance(dirs,list) or not all(isinstance(v,str) for v in dirs):
        raise ValueError("Invalid permissions.additionalDirectories")
    if choice is not None:
        # Never remove arbitrary folders or pre-existing user-managed roots.
        managed=read(drive_state).get("added",[])
        previous={v for v in managed if isinstance(v,str) and re.fullmatch(r"[A-Z]:\\",v)}
        keep=[v for v in dirs if v not in previous]
        added=[str(P(k+":/")) for k in choice if P(k+":/") not in map(P,keep)]
        if dirs!=keep+added:
            obj.setdefault("permissions",{})["additionalDirectories"]=keep+added
            save(path,obj)
        save(drive_state,{"added":added})
        dirs=keep+added
    letters=sorted({v[0].upper() for v in dirs if re.fullmatch(r"[A-Za-z]:[\\/]+",v)})
    roots=", ".join(k+":/" for k in letters)
    template=(bundle/"extras"/file_skill).read_text(encoding="utf8")
    write(cc/file_skill,template.replace("{{DRIVE_ROOTS}}",roots or "none"))
    note("/muse-files: "+(roots or "no additional drive roots"))

def settings(port,key,choice=None):
    base="http://127.0.0.1:"+str(port)
    for p in (bundle/"extras").rglob("*"):
        if p.is_file() and p!=bundle/"extras"/file_skill:write(cc/p.relative_to(bundle/"extras"),p.read_bytes())
    path=cc/"settings.json";obj=read(path);env=obj.setdefault("env",{})
    env.update(ANTHROPIC_BASE_URL=base,ANTHROPIC_AUTH_TOKEN=key,CLAUDE_CODE_AUTO_COMPACT_WINDOW="200000",ENABLE_TOOL_SEARCH="true",CLAUDE_CODE_ENABLE_GATEWAY_MODEL_DISCOVERY="1")
    for k in ["ANTHROPIC_MODEL","ANTHROPIC_DEFAULT_OPUS_MODEL","ANTHROPIC_DEFAULT_SONNET_MODEL","ANTHROPIC_DEFAULT_HAIKU_MODEL"]:env.setdefault(k,"auto")
    for k in ["NO_PROXY","no_proxy"]:env[k]=",".join(dict.fromkeys(filter(None,env.get(k,"").split(",")+["127.0.0.1","localhost"])))
    bash=next((p for p in [P(os.environ["ProgramFiles"])/"Git/bin/bash.exe",local/"Programs/Git/bin/bash.exe"] if p.exists()),None)
    if bash:env["CLAUDE_CODE_GIT_BASH_PATH"]=str(bash)
    hooks=obj.setdefault("hooks",{}).setdefault("PostToolUse",[])
    hook=cc/"hooks/muse_syntax.py"
    if not any("muse_syntax.py" in json.dumps(x) for x in hooks):
        hooks.append({"matcher":"^(Edit|Write)$","hooks":[{"type":"command","command":f'"{P(sys.executable).as_posix()}" -I "{hook.as_posix()}"',"timeout":10}]})
    save(path,obj)
    configure_files(choice)
    server={"command":str(py),"args":[str(root/"claude_muse_stdio.py")],"env":{"MUSE2API_URL":base}}
    for p in [roam/"Claude/claude_desktop_config.json",local/"Claude-3p/claude_desktop_config.json",local/"Claude-Data/claude_pzs8sxrjxfjjc/claude_desktop_config.json",home/".claude.json"]:
        obj=read(p);servers=obj.setdefault("mcpServers",{})
        servers["muse-ai"]=dict(server,type="stdio") if p==home/".claude.json" else server
        save(p,obj)
    lib=local/"Claude-3p/configLibrary";meta=read(lib/"_meta.json")
    entries=meta.setdefault("entries",[])
    ident=None
    for ent in entries:
        id0=ent.get("id","")
        if re.fullmatch("[a-fA-F0-9-]{36}",id0) and read(lib/(id0+".json")).get("inferenceGatewayBaseUrl","").rstrip("/")==base:
            ident=id0;break
    if not ident:
        ident=str(uuid.uuid4());entries.append({"id":ident,"name":"Muse2API"})
    profile=lib/(ident+".json");obj=read(profile)
    obj.update(inferenceProvider="gateway",inferenceCredentialKind="static",inferenceGatewayBaseUrl=base,inferenceGatewayApiKey=key)
    save(profile,obj);meta["appliedId"]=ident;save(lib/"_meta.json",meta)
    project=home/"Documents/Claude-Projects"
    project.mkdir(parents=True,exist_ok=True)
    launcher=cc/"bin/claude.cmd"
    write(launcher,'@echo off\r\nsetlocal\r\nset "cc="\r\nfor /f "delims=" %%i in (\'dir /s /b /a-d "%LOCALAPPDATA%\\Claude-3p\\claude-code\\claude.exe" 2^>nul\') do set "cc=%%i"\r\nif not defined cc set "cc=claude.exe"\r\n"%cc%" %*\r\nexit /b %errorlevel%\r\n')
    write(project/"OPEN_CLAUDE.cmd",'@echo off\r\ncd /d "%~dp0"\r\ncall "%USERPROFILE%\\.claude\\bin\\claude.cmd"\r\n')
    if test:return
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,"Environment",0,winreg.KEY_READ|winreg.KEY_SET_VALUE) as reg:
        try:u,kind=winreg.QueryValueEx(reg,"Path")
        except FileNotFoundError:u,kind="",winreg.REG_EXPAND_SZ
        if str(launcher.parent).lower() not in u.lower().split(";"):winreg.SetValueEx(reg,"Path",0,kind,u.rstrip(";")+";"+str(launcher.parent))

def source():
    src=bundle/"app"
    if (root/"pyproject.toml").exists() and 'version = "0.6.0"' not in (root/"pyproject.toml").read_text(encoding="utf8"):
        raise RuntimeError("Different Muse2API version found. No downgrade performed.")
    for p in src.rglob("*"):
        if not p.is_file():continue
        rel=p.relative_to(src);target=root/rel
        if target.exists() and rel.as_posix() not in ["muse_mcp_server.py","claude_muse_stdio.py","src/muse2api/core/tools.py","src/muse2api/api/routes/messages.py","src/muse2api/api/routes/__init__.py","src/muse2api/drivers/browser/driver.py","src/muse2api/drivers/browser/chromium.py","profile_login.py"]:continue
        write(target,p.read_bytes())
def credentials():
    code="import dotenv,json;print(json.dumps(dotenv.dotenv_values('.env')))"
    return json.loads(run([py,"-c",code],cwd=root,capture_output=True,text=True).stdout)
def dashboard_shortcut():
    # Respect Desktop redirection and never touch a real Desktop during self-test.
    launcher=root/"OPEN_DASHBOARD_COPY_KEY.bat"
    desktop=home/"Desktop thử nghiệm"
    if test:desktop.mkdir(exist_ok=True)
    env=dict(os.environ,M2_DASH_TARGET=str(launcher),M2_TEST_DESKTOP=str(desktop) if test else "")
    code=r"""
$ErrorActionPreference = 'Stop'
$folder = if ($env:M2_TEST_DESKTOP) { $env:M2_TEST_DESKTOP } else { [Environment]::GetFolderPath('DesktopDirectory') }
if (!$folder -or !(Test-Path -LiteralPath $folder -PathType Container)) { throw 'Desktop unavailable' }
# WScript.Shell may use the legacy Windows code page when saving a .lnk.
$short = (New-Object -ComObject Scripting.FileSystemObject).GetFolder($folder).ShortPath
if ($short) { $folder = $short }
$path = Join-Path $folder 'Muse2API Dashboard.lnk'
$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut($path)
if (Test-Path -LiteralPath $path) {
    if ($link.TargetPath -ne $env:M2_DASH_TARGET -or $link.Arguments) { throw 'Shortcut name already in use' }
    return
}
$link.TargetPath = $env:M2_DASH_TARGET
$link.WorkingDirectory = Split-Path -Parent $env:M2_DASH_TARGET
$link.IconLocation = "$env:SystemRoot\System32\shell32.dll,13"
$link.Description = 'Open local Muse2API Dashboard and copy Admin Key to clipboard'
$link.Save()
if ($shell.CreateShortcut($path).TargetPath -ne $env:M2_DASH_TARGET) { throw 'Shortcut verification failed' }
"""
    try:
        run(["powershell.exe","-NoProfile","-NonInteractive","-Command",code],
            env=env,capture_output=True,timeout=25)
        note("Dashboard: Muse2API Dashboard (Desktop) or /muse-dashboard (Claude Code)")
    except (OSError,sp.SubprocessError):
        if test:raise
        warn("Desktop shortcut unavailable or name in use. Use /muse-dashboard or OPEN_DASHBOARD_COPY_KEY.bat.")

def launchers(port):
    startup=roam/"Microsoft/Windows/Start Menu/Programs/Startup"
    vbs='Set shell = CreateObject("WScript.Shell")\r\nshell.CurrentDirectory = "'+str(root)+'"\r\nshell.Run "cmd.exe /d /c """"'+str(py.with_name("pythonw.exe"))+'"" -m muse2api >> ""'+str(root/"data/gateway.log")+'"" 2>&1""", 0, False\r\n'
    for p in [root/"START_MUSE2API_HIDDEN.vbs",startup/"Muse2API_AutoStart.vbs"]:write(p,vbs.encode("utf-16"))
    write(root/"START_MUSE2API.bat",'@echo off\r\ncd /d "%~dp0"\r\n".venv\\Scripts\\python.exe" -m muse2api\r\nif errorlevel 1 pause\r\n')
    write(root/"OPEN_DASHBOARD_COPY_KEY.bat",'@echo off\r\ncd /d "%~dp0"\r\n".venv\\Scripts\\python.exe" -c "import dotenv,subprocess;subprocess.run([\'clip.exe\'],input=dotenv.dotenv_values(\'.env\')[\'MUSE2API_ADMIN_KEY\'].encode(),check=True)"\r\nstart "" http://127.0.0.1:'+str(port)+'/dashboard\r\n')
    dashboard_shortcut()

def selftest():
    source();settings(18610,"test-only");launchers(18610)
    p=cc/"settings.json";obj=read(p);obj["custom"]=True;obj["env"]["OTHER"]="kept";save(p,obj)
    write(root/".env","PRESERVE=1");write(root/"data/keep","keep")
    changed.clear();source();settings(18610,"test-only");launchers(18610)
    assert not changed,changed
    assert (home/"Desktop thử nghiệm/Muse2API Dashboard.lnk").is_file()
    assert "muse_open_dashboard" in (cc/"skills/muse-dashboard/SKILL.md").read_text(encoding="utf8")
    assert "http://127.0.0.1:18610/dashboard" in (root/"OPEN_DASHBOARD_COPY_KEY.bat").read_text()
    note("PASS: Desktop shortcut + /muse-dashboard")
    assert read(p)["custom"] and read(p)["env"]["OTHER"]=="kept" and len(read(p)["hooks"]["PostToolUse"])==1
    assert (root/".env").read_text()=="PRESERVE=1" and (root/"data/keep").read_text()=="keep"
    assert (cc/file_skill).is_file() and "permissions" not in read(p)
    assert "none" in (cc/file_skill).read_text(encoding="utf8")
    drives={"C":3,"E":2,"N":4,"O":5,"R":6,"Z":1}
    assert select_drives("all",drives)==["C","E","R"]
    assert select_drives(" c:,E,e n o ",drives)==["C","E","N","O"]
    assert select_drives("",drives) is None
    for invalid in ["Z","A","C,unknown","D:/private","*"]:
        try:select_drives(invalid,drives)
        except ValueError:continue
        raise AssertionError(invalid)
    initial={"defaultMode":"default","deny":["Read(./private/**)"],
             "additionalDirectories":["c:/","E:/Tài liệu"]}
    obj=read(p)
    obj["permissions"]=initial
    save(p,obj)
    settings(18610,"test-only",select_drives("ALL",drives))
    assert read(p)["permissions"]["additionalDirectories"]==["c:/","E:/Tài liệu","E:\\","R:\\"]
    assert read(drive_state)["added"]==["E:\\","R:\\"]
    assert "C:/, E:/, R:/" in (cc/file_skill).read_text(encoding="utf8")
    changed.clear()
    configure_files(None)
    configure_files(select_drives("ALL",drives))
    assert not changed,changed
    configure_files(["N"])
    assert read(p)["permissions"]["additionalDirectories"]==["c:/","E:/Tài liệu","N:\\"]
    configure_files(select_drives("NONE",drives))
    assert read(p)==obj and read(drive_state)["added"]==[]
    badge(True,"/muse-files: ALL, chọn ổ, giữ nguyên, gỡ quyền và bảo toàn cấu hình")
    for p in root.rglob("*.py"):compile(p.read_bytes(),str(p),"exec")
    run([sys.executable,"-c","import ast,pathlib; [ast.parse(p.read_bytes()) for p in pathlib.Path('.').rglob('*.py')]"],cwd=root)
    note("PASS: clean deployment + repeat run + preserve config/data + Python syntax")
def main():
    if test:return selftest()
    if mode=="--drives":
        if not (root/"pyproject.toml").is_file() or not (cc/"settings.json").is_file():
            raise RuntimeError("Install Muse2API first")
        configure_files(ask_drives())
        return
    if not verify:
        choice=ask_drives()
        root.mkdir(parents=True,exist_ok=True)
        lock=(root/".setup.lock").open("a+b")
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        note("1/7 Deploy Muse2API 0.6.0 and Claude adapters")
        source()
        note("2/7 Check Git, Claude, browser, Node.js, gh and glab")
        refresh()
        for name,pkg in [("git","Git.Git"),("node","OpenJS.NodeJS.LTS"),("gh","GitHub.cli"),("glab","GLab.GLab")]:
            if not shutil.which(name):ensure(pkg,name!="node")
            if not shutil.which(name):warn(name+" is unavailable")
        if not browser():ensure("Google.Chrome")
        if not browser():raise RuntimeError("Install Chrome or Edge")
        desktop=ps("(Get-AppxPackage -Name Claude | Select-Object -First 1).PackageFamilyName")
        classic=local/"AnthropicClaude/claude.exe"
        if not desktop and not classic.exists() and not (local/"Programs/Claude/Claude.exe").exists():
            ensure("Anthropic.Claude",False)
            desktop=ps("(Get-AppxPackage -Name Claude | Select-Object -First 1).PackageFamilyName")
        if not cli():ensure("Anthropic.ClaudeCode")
        note("3/7 Check virtual environment and packages")
        if not py.exists() or sp.call([py,"-m","pip","--version"],stdout=sp.DEVNULL):
            if (root/".venv").exists():(root/".venv").rename(root/(".venv.old-"+stamp))
            run([sys.executable,"-m","venv",root/".venv"])
        if sp.call([py,"-c","import muse2api.api.routes.messages,muse_mcp_server,pytest,dotenv"],cwd=root,stderr=sp.DEVNULL):
            run([py,"-m","pip","install","-e",".","mcp>=1,<2","httpx","python-dotenv","pytest"],cwd=root)
        run([py,"-m","pip","check"],cwd=root)
        note("4/7 Configure local browser driver, preserve credentials")
        p=root/".env";d=credentials() if p.exists() else {}
        text=p.read_text(encoding="utf-8-sig") if p.exists() else (root/".env.example").read_text(encoding="utf8")
        port=int(d.get("MUSE2API_PORT") or 18610)
        if not 1<=port<=65535:raise RuntimeError("Invalid port")
        vals=dict(HOST="127.0.0.1",PORT=str(port),DRIVER="browser",CHROMIUM_PATH=str(browser()),BROWSER_PROFILE_DIR=str(root/"data/browser-profile"),API_KEY=secrets.token_urlsafe(36),ADMIN_KEY=secrets.token_urlsafe(36))
        accounts=root/"data/accounts.json"
        empty=not accounts.exists() or accounts.read_text(encoding="utf-8-sig").strip() in ("","[]")
        dedicated=root/"data/muse-local-profile"
        first_login=empty and not silent and d.get("MUSE2API_DATA_DIR","data") in ("data","./data") and (not d.get("MUSE2API_BROWSER_PROFILE_DIR") or P(d["MUSE2API_BROWSER_PROFILE_DIR"])==dedicated)
        if first_login:
            with socket.socket() as check:
                check.settimeout(1)
                if check.connect_ex(("127.0.0.1",port))==0:raise RuntimeError("Close existing Muse2API before first login")
            vals.update(BROWSER_PROFILE_DIR=str(dedicated),HEADLESS="true",BROWSER_SITE_ISOLATION="true",KEEPALIVE_ENABLED="false",WARM_THREADS="0")
            if not d.get("MUSE2API_CDP_PORT"):
                with socket.socket() as free:
                    free.bind(("127.0.0.1",0))
                    vals["CDP_PORT"]=str(free.getsockname()[1])
        for n,v in vals.items():
            k="MUSE2API_"+n
            if d.get(k) and n not in ("HOST","DRIVER") and (n!="CHROMIUM_PATH" or P(d[k]).exists()):continue
            pattern=r"(?m)^[ \t]*"+k+r"[ \t]*=.*$"
            text=re.sub(pattern,lambda _:k+"="+v,text) if re.search(pattern,text) else text.rstrip()+"\n"+k+"="+v+"\n"
        if not p.exists() or text!=p.read_text(encoding="utf-8-sig"):write(p,text)
        (root/"data").mkdir(exist_ok=True)
    d=credentials();port=int(d["MUSE2API_PORT"]);key=d["MUSE2API_API_KEY"];url="http://127.0.0.1:"+str(port)
    if not verify:
        note("5/7 Claude Desktop, CLI, MCP, 200K, skills, agent, hooks, project folder")
        if first_login:
            note("Dang nhap Muse trong cua so rieng. Khong can sao chep cookie.")
            run([py,"-X","utf8","profile_login.py"],cwd=root,timeout=1300)
        settings(port,key,choice);launchers(port)
        note("Changed files: "+str(len(changed))+" ; backups if needed: "+str(back))
    note("6/7 Check local gateway and Claude Code")
    if not verify:
        with socket.socket() as sock:
            sock.settimeout(1)
            if sock.connect_ex(("127.0.0.1",port)):
                sp.Popen(["wscript.exe",str(root/"START_MUSE2API_HIDDEN.vbs")],cwd=root,creationflags=sp.CREATE_NO_WINDOW)
            else:
                note("Running service preserved. Updated Python files load at next gateway start.")
    client=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    def api(path,token=None,payload=None):
        headers={"Authorization":"Bearer "+token} if token else {}
        headers["Content-Type"]="application/json"
        req=urllib.request.Request(url+path,json.dumps(payload).encode() if payload else None,headers)
        with client.open(req,timeout=180 if path=="/v1/messages" else 5) as resp:return json.load(resp)
    for attempt in range(2 if verify else 45):
        try:
            if api("/healthz").get("ok"):break
        except OSError: pass
        time.sleep(1)
    else:raise RuntimeError("Gateway did not start, check data/gateway.log")
    run([py,"-c", """import asyncio,sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def check():
    async with stdio_client(StdioServerParameters(command=sys.executable,args=['claude_muse_stdio.py'])) as (r,w):
        async with ClientSession(r,w) as session:
            await session.initialize()
            names={t.name for t in (await session.list_tools()).tools}
            assert {'muse_generate_image','muse_chat','muse_gateway_status','muse_open_dashboard'} <= names
asyncio.run(check())
"""],cwd=root,timeout=45)
    note("MCP stdio handshake and Muse tools: OK")
    assert api("/v1/models",key)["data"]
    probe={"model":"claude","max_tokens":32,"messages":[{"role":"user","content":"Reply with only the sum of 29 and 14."}]}
    assert api("/v1/messages/count_tokens",key,probe)["input_tokens"]>0
    account=api("/admin/accounts",d["MUSE2API_ADMIN_KEY"])["data"]
    ready=any(x.get("enabled",True) and x.get("status") in ("active","ready") for x in account)
    note("Gateway + models + Anthropic token counting: OK. Active Muse account: "+str(ready))
    if cli():run([cli(),"--version"],cwd=root)
    else:warn("Claude Code unavailable")
    cfg=read(cc/"settings.json")
    assert cfg["env"]["ANTHROPIC_AUTH_TOKEN"]==key and cfg["env"]["ANTHROPIC_BASE_URL"]==url
    assert cfg["env"]["CLAUDE_CODE_AUTO_COMPACT_WINDOW"]=="200000"
    assert "muse-ai" in read(home/".claude.json")["mcpServers"]
    for name in ["hooks/muse_syntax.py","skills/muse-dev/SKILL.md","skills/muse-dashboard/SKILL.md","skills/muse-files/SKILL.md","agents/muse-review.md","bin/claude.cmd"]:
        assert (cc/name).is_file(),name
    if not verify:
        assert (roam/"Microsoft/Windows/Start Menu/Programs/Startup/Muse2API_AutoStart.vbs").is_file()
        assert (home/"Documents/Claude-Projects/OPEN_CLAUDE.cmd").exists()
        assert "muse-ai" in read(local/"Claude-3p/claude_desktop_config.json")["mcpServers"]
    if not ready:
        warn("Sign in to Muse in Dashboard, then run --chat-test")
        if not verify and not silent:os.startfile(str(root/"OPEN_DASHBOARD_COPY_KEY.bat"))
    elif mode=="--chat-test" or (not verify and not silent):
        for attempt in range(2):
            try:
                answer=api("/v1/messages",key,probe)
                break
            except urllib.error.HTTPError as err:
                if attempt or err.code not in (502,503,504):raise
                note("Temporary Muse error "+str(err.code)+". Checking idle state before one retry of the arithmetic test.")
                for wait in range(15):
                    time.sleep(3)
                    driver=api("/admin/status",d["MUSE2API_ADMIN_KEY"]).get("driver",{})
                    if driver.get("ok") and driver.get("busy_tabs")==0:break
                else:raise
        if not any(re.search(r"\b43\b",b.get("text","")) for b in answer.get("content",[])):raise RuntimeError("Muse chat did not return expected answer")
        note("Muse chat verified: 29 + 14 = 43")
        if cli():
            note("Checking Claude Code with a separate test session ...")
            with tempfile.TemporaryDirectory(prefix="muse-cli-") as sandbox:
                e=os.environ.copy()
                for k in list(e):
                    if k.startswith(("CLAUDE_","ANTHROPIC_")):e.pop(k)
                e.update(CLAUDE_CONFIG_DIR=sandbox,NO_PROXY="localhost,127.0.0.1")
                safe_env={k:v for k,v in cfg["env"].items() if k in ("ANTHROPIC_BASE_URL","ANTHROPIC_AUTH_TOKEN","ANTHROPIC_MODEL","CLAUDE_CODE_GIT_BASH_PATH","CLAUDE_CODE_AUTO_COMPACT_WINDOW")}
                (P(sandbox)/"settings.json").write_text(json.dumps({"env":safe_env}),encoding="utf8")
                result=sp.run([str(cli()),"-p","Return only the result of 29 plus 14.","--tools","","--strict-mcp-config","--setting-sources","user","--no-session-persistence","--max-turns","1","--output-format","json"],env=e,cwd=sandbox,capture_output=True,timeout=200)
                if result.returncode:raise RuntimeError("Claude Code could not complete a clean chat test")
                reply=json.loads(result.stdout)
                if reply.get("is_error") or not re.search(r"\b43\b",str(reply.get("result",""))):raise RuntimeError("Claude Code answer could not be verified")
                note("Claude Code -> Muse chat: PASS")
    if not verify:note("7/7 Desktop and project")
    if not verify and not silent:
        if desktop_open():note("Claude already open. Start a new session after reloading settings.")
        elif desktop:sp.Popen(["explorer.exe","shell:AppsFolder\\"+desktop+"!Claude"])
        elif classic.exists():os.startfile(str(classic))
        elif (local/"Programs/Claude/Claude.exe").exists():os.startfile(str(local/"Programs/Claude/Claude.exe"))
        else:warn("Claude Desktop missing")
        if not desktop_open():
            for t in range(25):
                time.sleep(2)
                if desktop_open():break
            else:warn("Desktop window not detected. OPEN_CLAUDE.cmd is available in the project folder.")
        if desktop_open():note("Claude Desktop window detected: OK")
    note("Choose folder: "+str(home/"Documents/Claude-Projects"))
    if warnings:sys.exit(2)
    note("PASS: "+(mode or "setup"))
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None
rc=0
try: main()
except SystemExit as exc:
    rc=int(exc.code or 0)
except Exception as exc:
    note("FAILED: "+type(exc).__name__+" "+(("Subprocess "+P(str(exc.cmd[0])).name+" exit="+str(getattr(exc,"returncode","timeout"))) if isinstance(exc,sp.SubprocessError) else str(exc)[:300]))
    rc=1
finally:
    summary(rc)
sys.exit(rc)


