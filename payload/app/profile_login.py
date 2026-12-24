"""Single-user login. Never import, export or copy browser credentials."""
import asyncio, contextlib, os, time
from pathlib import Path
from muse2api.accounts.model import Account
from muse2api.accounts.store import JsonAccountStore
from muse2api.config import get_settings
from muse2api.drivers.browser.chromium import ChromiumProcess,find_chromium
from muse2api.drivers.browser.cdp import CDPSession,CDPError
from muse2api.upstream.muse import NEW_THREAD_URL

PROFILE_ID = "acc_local_muse_profile"
READY = """(() => {
 if (location.origin !== 'https://muse.ai' || !location.pathname.startsWith('/thread/')) return false;
 const box = document.querySelector('textarea:not([disabled]):not([readonly])');
 return !!box && box.getClientRects().length>0 && document.readyState==='complete'
    && !document.querySelector('input[type=password]') &&
    !Array.from(document.querySelectorAll('button,a')).some(el=>el.getClientRects().length && /^(log in|sign in|đăng nhập)$/i.test(el.innerText.trim()));
})()"""
async def wait_ready(session,limit=1200,delay=1):
    consecutive=0
    end=time.monotonic()+limit
    while time.monotonic()<end and not session.closed:
        try:
            good=await session.evaluate(READY,timeout=4)
        except (TimeoutError,CDPError,asyncio.TimeoutError):
            good=False
        consecutive=consecutive+1 if good is True else 0
        if consecutive>=3:return
        await asyncio.sleep(delay)
    raise RuntimeError("Muse sign-in was cancelled or timed out. Rerun setup.")
async def register(store):
    if await store.load():raise RuntimeError("Existing accounts preserved. No login changes made.")
    await store.save([Account(id=PROFILE_ID,label="Muse - local browser profile")])
async def main():
    s=get_settings()
    store=JsonAccountStore(s.accounts_file)
    if await store.load():return
    profile=(Path.cwd()/"data"/"muse-local-profile").resolve()
    if (profile!=s.profile_dir.resolve() or profile.parent!=Path.cwd()/"data"
            or s.data_dir.resolve()!=profile.parent or s.host!="127.0.0.1"):
        raise RuntimeError("A dedicated local profile is required")
    s.ensure_dirs()
    browser=ChromiumProcess(find_chromium(s.chromium_path),s.cdp_port,profile,
                            headless=False,data_dir=s.data_dir,proxy=s.browser_proxy,site_isolation=True)
    if await browser.browser_ws_url():raise RuntimeError("Browser port already occupied")
    endpoint=await browser.start()
    if not browser.proc:raise RuntimeError("Refused to connect to an unrelated browser")
    control=await CDPSession.connect(endpoint)
    try:
        tabs=(await control.send("Target.getTargets"))["targetInfos"]
        target=next((t["targetId"] for t in tabs if t["type"]=="page" and t["url"]=="about:blank"),None)
        if not target:target=(await control.send("Target.createTarget",{"url":"about:blank"}))["targetId"]
        page=await CDPSession.connect(f"ws://127.0.0.1:{s.cdp_port}/devtools/page/{target}")
        try:
            await page.send("Page.navigate",{"url":NEW_THREAD_URL})
            await control.send("Target.activateTarget",{"targetId":target})
            print("Dang nhap Muse trong cua so rieng. Khi khung chat hien ra, setup se tu tiep tuc.",flush=True)
            await wait_ready(page)
        finally:await page.close()
    finally:
        with contextlib.suppress(Exception):await control.send("Browser.close",timeout=5)
        await control.close()
    await asyncio.wait_for(browser.proc.wait(),25)
    await register(store)
    print("Muse browser profile ready. Checking gateway next.",flush=True)
if __name__=="__main__":asyncio.run(main())
