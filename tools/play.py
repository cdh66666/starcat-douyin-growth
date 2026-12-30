"""Play at 1x in headless Chromium using a temporary, loopback-only server."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
import shutil
import sys
video=Path(sys.argv[1]) if len(sys.argv)>1 else Path('review/20261230_01_第四颗/final.mp4')
duration=int(sys.argv[2]) if len(sys.argv)>2 else 17
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path!='/final.mp4':
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type","video/mp4")
        self.send_header("Content-Length",str(video.stat().st_size))
        self.end_headers()
        with video.open("rb") as f:
            try:
                shutil.copyfileobj(f,self.wfile)
            except (ConnectionResetError, BrokenPipeError):
                pass  # Chromium may close its initial probe early
with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server,sync_playwright() as engine:
    Thread(target=server.serve_forever,daemon=True).start()
    browser=engine.chromium.launch(executable_path=shutil.which('chromium'),args=['--autoplay-policy=no-user-gesture-required','--disable-gpu'])
    page=browser.new_page(viewport={'width':405,'height':720})
    page.goto('http://127.0.0.1:%d/final.mp4'%server.server_port,wait_until='domcontentloaded')
    page.wait_for_selector('video',timeout=5000)
    result=page.evaluate('''async () => {
      const v=document.querySelector('video');
      v.muted=false;
      await v.play();
      return new Promise((resolve,reject)=>{
        v.onended=()=>resolve([v.currentTime,v.videoWidth,v.videoHeight,v.webkitAudioDecodedByteCount,v.getVideoPlaybackQuality().totalVideoFrames,v.getVideoPlaybackQuality().droppedVideoFrames]);
        v.onerror=()=>reject(v.error.message);
        setTimeout(()=>reject('timeout'),Math.max(35000,(v.duration+20)*1000));
      });
    }''')
    print(result)
    assert result[0:3]==[duration,1080,1920] and result[3]>0 and result[4]>=duration*24
    browser.close()
    server.shutdown()
